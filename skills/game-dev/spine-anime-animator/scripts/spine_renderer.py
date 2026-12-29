"""
Spine 3.8.75 Native Python Renderer & Live Wallpaper Exporter
Evaluates Spine 3.8.75 JSON skeletons (bones, bezier/stepped/linear timelines, transform constraints,
slot attachments, color/alpha modulation, additive/normal blending, region & weighted mesh deformation)
and renders crisp 60fps MP4, GIF, and diagnostic keyframe contact sheets.
"""
import sys
import os
import json
import math
import numpy as np
import cv2
import imageio
from PIL import Image, ImageDraw, ImageFont

def solve_bezier_y(cx1, cy1, cx2, cy2, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    # Newton-Raphson / binary search for t in [0, 1] where X(t) == x
    lo, hi = 0.0, 1.0
    t = x
    for _ in range(12):
        mt = 1.0 - t
        bx = 3.0 * mt * mt * t * cx1 + 3.0 * mt * t * t * cx2 + t * t * t
        if abs(bx - x) < 1e-5:
            break
        if bx < x:
            lo = t
        else:
            hi = t
        t = 0.5 * (lo + hi)
    mt = 1.0 - t
    by = 3.0 * mt * mt * t * cy1 + 3.0 * mt * t * t * cy2 + t * t * t
    return by

def eval_timeline(keys, time_sec, prop_names, defaults):
    if not keys:
        return dict(zip(prop_names, defaults))
    if time_sec <= keys[0].get("time", 0.0):
        return {p: keys[0].get(p, d) for p, d in zip(prop_names, defaults)}
    if time_sec >= keys[-1].get("time", 0.0):
        return {p: keys[-1].get(p, d) for p, d in zip(prop_names, defaults)}

    for i in range(len(keys) - 1):
        k0 = keys[i]
        k1 = keys[i + 1]
        t0 = k0.get("time", 0.0)
        t1 = k1.get("time", 0.0)
        if t0 <= time_sec <= t1:
            curve = k0.get("curve", "linear")
            if curve == "stepped" or t1 <= t0:
                alpha = 0.0
            elif isinstance(curve, (int, float)):
                cx1 = float(curve)
                cy1 = float(k0.get("c2", 0.0))
                cx2 = float(k0.get("c3", 1.0))
                cy2 = float(k0.get("c4", 1.0))
                alpha = solve_bezier_y(cx1, cy1, cx2, cy2, (time_sec - t0) / (t1 - t0))
            else:
                alpha = (time_sec - t0) / (t1 - t0)
            res = {}
            for p, d in zip(prop_names, defaults):
                v0 = k0.get(p, d)
                v1 = k1.get(p, d)
                res[p] = v0 + (v1 - v0) * alpha
            return res
    return dict(zip(prop_names, defaults))

def eval_attachment_timeline(keys, time_sec, setup_att):
    if not keys:
        return setup_att
    cur = setup_att
    for k in keys:
        if time_sec >= k.get("time", 0.0):
            cur = k.get("name", None)
        else:
            break
    return cur

def hex_to_rgba_f(h):
    if not h:
        return np.array([1.0, 1.0, 1.0, 1.0], dtype=np.float32)
    h = h.lstrip("#")
    return np.array([int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4, 6)], dtype=np.float32)

def eval_color_timeline(keys, time_sec, setup_hex):
    if not keys:
        return hex_to_rgba_f(setup_hex)
    if time_sec <= keys[0].get("time", 0.0):
        return hex_to_rgba_f(keys[0].get("color", setup_hex))
    if time_sec >= keys[-1].get("time", 0.0):
        return hex_to_rgba_f(keys[-1].get("color", setup_hex))
    for i in range(len(keys) - 1):
        k0, k1 = keys[i], keys[i + 1]
        t0, t1 = k0.get("time", 0.0), k1.get("time", 0.0)
        if t0 <= time_sec <= t1:
            c0 = hex_to_rgba_f(k0.get("color", setup_hex))
            c1 = hex_to_rgba_f(k1.get("color", setup_hex))
            alpha = (time_sec - t0) / max(1e-6, t1 - t0)
            return c0 + (c1 - c0) * alpha
    return hex_to_rgba_f(setup_hex)

class SpineSceneEvaluator:
    def __init__(self, json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)
        self.base_dir = os.path.dirname(json_path)
        self.images_dir = os.path.normpath(os.path.join(self.base_dir, self.data["skeleton"].get("images", "./images/")))
        self.W = int(self.data["skeleton"]["width"])
        self.H = int(self.data["skeleton"]["height"])
        self.bones_setup = self.data["bones"]
        self.bone_idx_map = {b["name"]: i for i, b in enumerate(self.bones_setup)}
        self.slots_setup = self.data["slots"]
        self.transforms_setup = sorted(self.data.get("transform", []), key=lambda c: c.get("order", 0))
        self.attachments = self.data["skins"][0]["attachments"]
        self.textures = {}
        for slot_name, att_dict in self.attachments.items():
            for att_name, att_data in att_dict.items():
                img_name = att_data.get("path", att_data.get("name", att_name))
                if img_name not in self.textures:
                    p = os.path.join(self.images_dir, f"{img_name}.png")
                    if os.path.exists(p):
                        self.textures[img_name] = np.array(Image.open(p).convert("RGBA"))

    def evaluate_pose(self, anim_name, time_sec):
        anim = self.data.get("animations", {}).get(anim_name, {})
        bones_anim = anim.get("bones", {})

        # 1. Compute local animated bone transforms
        local_bones = []
        for b in self.bones_setup:
            bname = b["name"]
            bt = bones_anim.get(bname, {})
            rot_off = eval_timeline(bt.get("rotate", []), time_sec, ["angle"], [0.0])["angle"]
            trans_off = eval_timeline(bt.get("translate", []), time_sec, ["x", "y"], [0.0, 0.0])
            scale_mul = eval_timeline(bt.get("scale", []), time_sec, ["x", "y"], [1.0, 1.0])

            local_bones.append({
                "name": bname,
                "parent": b.get("parent", None),
                "x": b.get("x", 0.0) + trans_off["x"],
                "y": b.get("y", 0.0) + trans_off["y"],
                "setup_x": b.get("x", 0.0),
                "setup_y": b.get("y", 0.0),
                "rotation": b.get("rotation", 0.0) + rot_off,
                "scaleX": b.get("scaleX", 1.0) * scale_mul["x"],
                "scaleY": b.get("scaleY", 1.0) * scale_mul["y"],
                "dx_anim": trans_off["x"],
                "dy_anim": trans_off["y"],
                "sx_anim": scale_mul["x"],
                "sy_anim": scale_mul["y"]
            })

        # Helper to compute world transforms for all bones
        world_bones = {}
        def update_world():
            for lb in local_bones:
                bname = lb["name"]
                p = lb["parent"]
                if p is None:
                    rad = math.radians(lb["rotation"])
                    c, s = math.cos(rad), math.sin(rad)
                    world_bones[bname] = {
                        "wx": lb["x"], "wy": lb["y"],
                        "wrot": lb["rotation"],
                        "wsx": lb["scaleX"], "wsy": lb["scaleY"],
                        "a": c * lb["scaleX"], "b": -s * lb["scaleY"],
                        "c": s * lb["scaleX"], "d": c * lb["scaleY"],
                        "dx_anim": lb["dx_anim"], "dy_anim": lb["dy_anim"]
                    }
                else:
                    pw = world_bones[p]
                    # Parent matrix transforms local (x, y)
                    wx = pw["wx"] + pw["a"] * lb["x"] + pw["b"] * lb["y"]
                    wy = pw["wy"] + pw["c"] * lb["x"] + pw["d"] * lb["y"]
                    wrot = pw["wrot"] + lb["rotation"]
                    wsx = pw["wsx"] * lb["scaleX"]
                    wsy = pw["wsy"] * lb["scaleY"]
                    rad = math.radians(wrot)
                    c, s = math.cos(rad), math.sin(rad)
                    world_bones[bname] = {
                        "wx": wx, "wy": wy,
                        "wrot": wrot, "wsx": wsx, "wsy": wsy,
                        "a": c * wsx, "b": -s * wsy,
                        "c": s * wsx, "d": c * wsy,
                        "dx_anim": lb["dx_anim"], "dy_anim": lb["dy_anim"]
                    }

        update_world()

        # 2. Apply Transform Constraints (parallax & gaze/blink tracking)
        for tc in self.transforms_setup:
            target = world_bones[tc["target"]]
            tmix = tc.get("translateMix", 1.0)
            if tmix != 0.0:
                tx = target["dx_anim"] * tmix
                ty = target["dy_anim"] * tmix
                for bname in tc["bones"]:
                    lb = local_bones[self.bone_idx_map[bname]]
                    # Add displacement in world/local space
                    p = lb["parent"]
                    if p is not None and not tc.get("local", False):
                        pw = world_bones[p]
                        prad = math.radians(pw["wrot"])
                        lb["x"] += tx * math.cos(prad) + ty * math.sin(prad)
                        lb["y"] += -tx * math.sin(prad) + ty * math.cos(prad)
                    else:
                        lb["x"] += tx
                        lb["y"] += ty
            update_world()

        return world_bones

    def spine_to_screen(self, wx, wy):
        return wx + self.W / 2.0, self.H / 2.0 - wy

    def render_frame(self, anim_name, time_sec, draw_bones=False):
        world_bones = self.evaluate_pose(anim_name, time_sec)
        anim = self.data.get("animations", {}).get(anim_name, {})
        slots_anim = anim.get("slots", {})

        canvas = np.zeros((self.H, self.W, 4), dtype=np.float32)
        canvas[:, :, 3] = 1.0

        active_clip_mask = None
        clip_end_slot = None

        for slot in self.slots_setup:
            sname = slot["name"]
            bname = slot["bone"]
            st = slots_anim.get(sname, {})
            att_name = eval_attachment_timeline(st.get("attachment", []), time_sec, slot.get("attachment", None))
            if not att_name:
                if clip_end_slot is not None and sname == clip_end_slot:
                    active_clip_mask = None
                    clip_end_slot = None
                continue
            att = self.attachments.get(sname, {}).get(att_name, None)
            if not att:
                if clip_end_slot is not None and sname == clip_end_slot:
                    active_clip_mask = None
                    clip_end_slot = None
                continue

            att_type = att.get("type", "region")

            if att_type == "clipping":
                verts = att.get("vertices", [])
                bw = world_bones[bname]
                pts = []
                for i in range(0, len(verts), 2):
                    lx, ly = verts[i], verts[i + 1]
                    wx = bw["wx"] + bw["a"] * lx + bw["b"] * ly
                    wy = bw["wy"] + bw["c"] * lx + bw["d"] * ly
                    sx, sy = self.spine_to_screen(wx, wy)
                    pts.append([sx, sy])
                if len(pts) >= 3:
                    mask = np.zeros((self.H, self.W), dtype=np.float32)
                    poly_arr = np.array(pts, dtype=np.int32)
                    cv2.fillPoly(mask, [poly_arr], 1.0)
                    active_clip_mask = mask
                    clip_end_slot = att.get("end", None)
                continue

            img_key = att.get("path", att.get("name", att_name))
            tex = self.textures.get(img_key, None)
            if tex is None:
                if clip_end_slot is not None and sname == clip_end_slot:
                    active_clip_mask = None
                    clip_end_slot = None
                continue

            rgba_mod = eval_color_timeline(st.get("color", []), time_sec, slot.get("color", "ffffffff"))
            blend_mode = slot.get("blend", "normal")

            if att_type == "region":
                self._blend_region(canvas, tex, att, world_bones[bname], rgba_mod, blend_mode, clip_mask=active_clip_mask)
            elif att_type == "mesh":
                self._blend_mesh(canvas, tex, att, world_bones, rgba_mod, blend_mode, clip_mask=active_clip_mask)

            if clip_end_slot is not None and sname == clip_end_slot:
                active_clip_mask = None
                clip_end_slot = None

        out = np.clip(canvas[:, :, :3] * 255.0, 0, 255).astype(np.uint8)
        if draw_bones:
            out = self._draw_bone_overlay(out, world_bones)
        return out

    def _composite_layer(self, canvas, warped_rgba, rgba_mod, blend_mode, clip_mask=None):
        src_a = (warped_rgba[:, :, 3].astype(np.float32) / 255.0) * rgba_mod[3]
        if clip_mask is not None:
            src_a = src_a * clip_mask
        if src_a.max() <= 0.001:
            return
        src_rgb = (warped_rgba[:, :, :3].astype(np.float32) / 255.0) * rgba_mod[:3]
        if blend_mode == "additive":
            canvas[:, :, :3] = np.clip(canvas[:, :, :3] + src_rgb * src_a[:, :, None], 0.0, 1.0)
        else:
            canvas[:, :, :3] = src_rgb * src_a[:, :, None] + canvas[:, :, :3] * (1.0 - src_a[:, :, None])

    def _blend_region(self, canvas, tex, att, bw, rgba_mod, blend_mode, clip_mask=None):
        th, tw = tex.shape[:2]
        ax = att.get("x", 0.0)
        ay = att.get("y", 0.0)
        arot = att.get("rotation", 0.0)
        asx = att.get("scaleX", 1.0) * (att["width"] / float(tw))
        asy = att.get("scaleY", 1.0) * (att["height"] / float(th))

        # Four corners of texture (0,0), (tw,0), (tw,th), (0,th) in attachment local space:
        # top-left is (-w/2, +h/2)
        hw, hh = att["width"] * att.get("scaleX", 1.0) / 2.0, att["height"] * att.get("scaleY", 1.0) / 2.0
        rad = math.radians(arot)
        ca, sa = math.cos(rad), math.sin(rad)

        src_pts = np.array([[0, 0], [tw, 0], [tw, th]], dtype=np.float32)
        local_corners = [(-hw, hh), (hw, hh), (hw, -hh)]
        dst_pts = []
        for lx0, ly0 in local_corners:
            bx = ax + lx0 * ca - ly0 * sa
            by = ay + lx0 * sa + ly0 * ca
            wx = bw["wx"] + bw["a"] * bx + bw["b"] * by
            wy = bw["wy"] + bw["c"] * bx + bw["d"] * by
            sx, sy = self.spine_to_screen(wx, wy)
            dst_pts.append([sx, sy])
        dst_pts = np.array(dst_pts, dtype=np.float32)
        M = cv2.getAffineTransform(src_pts, dst_pts)
        warped = cv2.warpAffine(tex, M, (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        self._composite_layer(canvas, warped, rgba_mod, blend_mode, clip_mask=clip_mask)

    def _blend_mesh(self, canvas, tex, att, world_bones, rgba_mod, blend_mode, clip_mask=None):
        th, tw = tex.shape[:2]
        uvs = att["uvs"]
        verts = att["vertices"]
        tris = att["triangles"]
        n_verts = len(uvs) // 2

        src_xy = np.zeros((n_verts, 2), dtype=np.float32)
        dst_xy = np.zeros((n_verts, 2), dtype=np.float32)

        for i in range(n_verts):
            src_xy[i, 0] = uvs[2 * i] * tw
            src_xy[i, 1] = uvs[2 * i + 1] * th

        # Parse weighted vertices
        idx = 0
        for i in range(n_verts):
            bcount = int(verts[idx])
            idx += 1
            wx_sum, wy_sum = 0.0, 0.0
            for _ in range(bcount):
                b_idx = int(verts[idx])
                lx = verts[idx + 1]
                ly = verts[idx + 2]
                w = verts[idx + 3]
                idx += 4
                bname = self.bones_setup[b_idx]["name"]
                bw = world_bones[bname]
                wx = bw["wx"] + bw["a"] * lx + bw["b"] * ly
                wy = bw["wy"] + bw["c"] * lx + bw["d"] * ly
                wx_sum += wx * w
                wy_sum += wy * w
            sx, sy = self.spine_to_screen(wx_sum, wy_sum)
            dst_xy[i, 0] = sx
            dst_xy[i, 1] = sy

        warped_rgb_acc = np.zeros((self.H, self.W, 3), dtype=np.float32)
        warped_a_acc = np.zeros((self.H, self.W), dtype=np.float32)
        for t in range(0, len(tris), 3):
            i0, i1, i2 = tris[t], tris[t + 1], tris[t + 2]
            s_tri = np.array([src_xy[i0], src_xy[i1], src_xy[i2]], dtype=np.float32)
            d_tri = np.array([dst_xy[i0], dst_xy[i1], dst_xy[i2]], dtype=np.float32)

            x_min = max(0, int(math.floor(d_tri[:, 0].min())))
            x_max = min(self.W, int(math.ceil(d_tri[:, 0].max())) + 1)
            y_min = max(0, int(math.floor(d_tri[:, 1].min())))
            y_max = min(self.H, int(math.ceil(d_tri[:, 1].max())) + 1)
            if x_max <= x_min or y_max <= y_min:
                continue

            s_x0 = max(0, int(math.floor(s_tri[:, 0].min())) - 2)
            s_x1 = min(tw, int(math.ceil(s_tri[:, 0].max())) + 3)
            s_y0 = max(0, int(math.floor(s_tri[:, 1].min())) - 2)
            s_y1 = min(th, int(math.ceil(s_tri[:, 1].max())) + 3)
            if s_x1 <= s_x0 or s_y1 <= s_y0:
                continue

            s_tri_local = s_tri - np.array([s_x0, s_y0], dtype=np.float32)
            d_tri_local = d_tri - np.array([x_min, y_min], dtype=np.float32)

            M = cv2.getAffineTransform(s_tri_local, d_tri_local)
            bw_box, bh_box = x_max - x_min, y_max - y_min
            sub_tex = tex[s_y0:s_y1, s_x0:s_x1]
            sub_warp = cv2.warpAffine(sub_tex, M, (bw_box, bh_box), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

            tri_mask = np.zeros((bh_box, bw_box), dtype=np.uint8)
            cv2.fillConvexPoly(tri_mask, np.round(d_tri_local).astype(np.int32), 255, lineType=cv2.LINE_AA)
            w_f = (tri_mask.astype(np.float32) / 255.0) * (sub_warp[:, :, 3].astype(np.float32) / 255.0)
            roi_rgb = warped_rgb_acc[y_min:y_max, x_min:x_max]
            roi_a = warped_a_acc[y_min:y_max, x_min:x_max]
            # Only write where tri_mask > 0 and not yet written, or blend seam
            new_mask = (tri_mask > 0) & (roi_a < 0.99)
            roi_rgb[new_mask] = sub_warp[:, :, :3][new_mask].astype(np.float32)
            roi_a[new_mask] = np.maximum(roi_a[new_mask], w_f[new_mask])

        warped_mesh = np.zeros((self.H, self.W, 4), dtype=np.uint8)
        warped_mesh[:, :, :3] = np.clip(warped_rgb_acc, 0, 255).astype(np.uint8)
        warped_mesh[:, :, 3] = np.clip(warped_a_acc * 255.0, 0, 255).astype(np.uint8)
        self._composite_layer(canvas, warped_mesh, rgba_mod, blend_mode, clip_mask=clip_mask)

    def _draw_bone_overlay(self, rgb_img, world_bones):
        pil_im = Image.fromarray(rgb_img)
        draw = ImageDraw.Draw(pil_im, "RGBA")
        for b in self.bones_setup:
            bname = b["name"]
            if bname == "root":
                continue
            bw = world_bones[bname]
            sx, sy = self.spine_to_screen(bw["wx"], bw["wy"])
            length = b.get("length", 25.0)
            ex_w = bw["wx"] + bw["a"] * length
            ey_w = bw["wy"] + bw["c"] * length
            ex, ey = self.spine_to_screen(ex_w, ey_w)
            col_hex = b.get("color", "00e5ffff")
            rgba = tuple(int(col_hex[i:i+2], 16) for i in (0, 2, 4)) + (220,)
            draw.line([(sx, sy), (ex, ey)], fill=rgba, width=3)
            draw.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 255, 255, 240), outline=rgba, width=2)
        return np.array(pil_im)

    def render_video(self, anim_name, duration, fps, mp4_path, gif_path=None, scale=0.5):
        n_frames = int(round(duration * fps))
        out_w = (int(round(self.W * scale)) // 2) * 2
        out_h = (int(round(self.H * scale)) // 2) * 2
        writer = imageio.get_writer(mp4_path, fps=fps, codec="libx264", quality=8, pixelformat="yuv420p", macro_block_size=2)
        gif_frames = []
        for i in range(n_frames):
            t = (i / float(fps))
            rgb = self.render_frame(anim_name, t, draw_bones=False)
            if scale != 1.0:
                rgb_small = cv2.resize(rgb, (out_w, out_h), interpolation=cv2.INTER_AREA)
            else:
                rgb_small = rgb
            writer.append_data(rgb_small)
            if gif_path and (i % 2 == 0):
                gif_frames.append(Image.fromarray(rgb_small))
        writer.close()
        if gif_path and gif_frames:
            gif_frames[0].save(
                gif_path,
                save_all=True,
                append_images=gif_frames[1:],
                duration=int(round(1000.0 / (fps / 2.0))),
                loop=0,
                optimize=True
            )

if __name__ == "__main__":
    json_path = sys.argv[1]      # python spine_renderer.py rig.json output_folder
    export_dir = sys.argv[2]
    os.makedirs(export_dir, exist_ok=True)

    evaluator = SpineSceneEvaluator(json_path)

    # Render key diagnostic frames (open, blink closed at 1.12s, gaze shift + hair wave at 1.80s, bone rig overlay)
    f_open = evaluator.render_frame("idle_live_wallpaper", 0.0, draw_bones=False)
    f_blink = evaluator.render_frame("idle_live_wallpaper", 1.12, draw_bones=False)
    f_wave = evaluator.render_frame("idle_live_wallpaper", 1.80, draw_bones=False)
    f_rig = evaluator.render_frame("idle_live_wallpaper", 0.0, draw_bones=True)

    Image.fromarray(f_open).save(os.path.join(export_dir, "frame_00_open.png"))
    Image.fromarray(f_blink).save(os.path.join(export_dir, "frame_01_blink.png"))
    Image.fromarray(f_wave).save(os.path.join(export_dir, "frame_02_wave_gaze.png"))
    Image.fromarray(f_rig).save(os.path.join(export_dir, "frame_03_spine_rig_overlay.png"))
    print("Saved 4 diagnostic frames.")

    mp4_out = os.path.join(export_dir, "Live_Wallpaper.mp4")
    gif_out = os.path.join(export_dir, "Live_Preview.gif")
    evaluator.render_video("idle_live_wallpaper", duration=6.0, fps=24, mp4_path=mp4_out, gif_path=gif_out, scale=0.5)
    print(f"Saved MP4 ({os.path.getsize(mp4_out)} bytes) and GIF ({os.path.getsize(gif_out)} bytes).")
