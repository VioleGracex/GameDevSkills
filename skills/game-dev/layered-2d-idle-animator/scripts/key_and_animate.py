"""key_and_animate.py - Generalized chroma-green layer keyer + premultiplied bilinear smooth
idle animator for 2D anime/gacha characters.

Eliminates:
  - Green halos around dark horns/hair (luminance-safe despill, zero destructive choke)
  - Outline pixelation/shimmering during motion (true premultiplied bilinear sub-pixel warp)
  - Sloppy blink smudges (tight dual-ellipse eye-only overlay intersected with valid alpha)
"""
import argparse
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def key_and_despill_smooth(im_rgba):
    arr = np.array(im_rgba, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    max_rb = np.maximum(r, b)
    avg_rb = 0.5 * (r + b)
    green_excess = g - max_rb

    low, high = 16.0, 82.0
    bg_strength = np.clip((green_excess - low) / (high - low), 0.0, 1.0)
    alpha = (1.0 - bg_strength) * 255.0

    cr, cg, cb = arr[4, 4, :3]
    dist_bg = np.sqrt((r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2)
    alpha = np.where(dist_bg < 55.0, 0.0, alpha)
    alpha = np.where(alpha < 12.0, 0.0, alpha)

    spill = (g > max_rb) & (alpha > 0)
    g_clean = np.where(spill, avg_rb, g)
    edge_band = (alpha > 0) & (alpha < 245) & (g_clean > max_rb - 2.0)
    g_clean = np.where(edge_band, np.minimum(g_clean, avg_rb), g_clean)

    keep = alpha > 0
    out = np.stack([
        np.where(keep, r, 0.0),
        np.where(keep, g_clean, 0.0),
        np.where(keep, b, 0.0),
        alpha,
    ], axis=-1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGBA")


def bilinear_warp_premul(rgba_arr, map_x, map_y):
    h, w = rgba_arr.shape[:2]
    arr = rgba_arr.astype(np.float32)
    a = arr[..., 3:4] / 255.0
    pre = np.concatenate([arr[..., :3] * a, arr[..., 3:4]], axis=-1)

    x0 = np.floor(map_x).astype(np.int32)
    y0 = np.floor(map_y).astype(np.int32)
    x1 = np.clip(x0 + 1, 0, w - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)
    x0 = np.clip(x0, 0, w - 1)
    y0 = np.clip(y0, 0, h - 1)

    fx = (map_x - x0)[..., None]
    fy = (map_y - y0)[..., None]

    top = pre[y0, x0] * (1.0 - fx) + pre[y0, x1] * fx
    bot = pre[y1, x0] * (1.0 - fx) + pre[y1, x1] * fx
    out_pre = top * (1.0 - fy) + bot * fy

    a_out = out_pre[..., 3:4] / 255.0
    rgb_out = np.where(a_out > 0.004, out_pre[..., :3] / np.maximum(a_out, 0.004), 0.0)
    return np.concatenate([np.clip(rgb_out, 0, 255), np.clip(out_pre[..., 3:4], 0, 255)], axis=-1).astype(np.uint8)


def make_checker(w, h, cell=14):
    bg = Image.new("RGBA", (w, h), (38, 40, 48, 255))
    d = ImageDraw.Draw(bg)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(56, 58, 70, 255))
    return bg


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--body", required=True, help="Chroma-green clean body PNG.")
    p.add_argument("--blink", help="Optional chroma-green closed-eye blink PNG (same framing as --body).")
    p.add_argument("--prop", help="Optional chroma-green isolated prop/crystal PNG.")
    p.add_argument("--vfx", help="Optional chroma-green isolated swirl/aura VFX PNG.")
    p.add_argument("--layers-dir", required=True, help="Output folder for keyed transparent PNG layers.")
    p.add_argument("--out-webp", required=True, help="Output animated transparent WebP path.")
    p.add_argument("--verify-dir", help="Optional folder for close-up dark-checkerboard verification PNGs.")
    p.add_argument("--width", type=int, default=768)
    p.add_argument("--height", type=int, default=1024)
    p.add_argument("--frames", type=int, default=48)
    p.add_argument("--fps", type=int, default=16)
    p.add_argument("--bust-strength", type=float, default=1.0, help="Chest bounce multiplier (0=off, 1=dynamic).")
    p.add_argument("--bust-center", type=float, nargs=2, default=[0.525, 0.275])
    p.add_argument("--eye-box", type=float, nargs=4, default=[0.452, 0.098, 0.568, 0.125])
    p.add_argument("--feet-y", type=float, default=0.92)
    p.add_argument("--rigid-head-y", type=float, default=0.165, help="Normalized Y above which head+horns stay rigid (zero hair-sway bending).")
    args = p.parse_args()

    os.makedirs(args.layers_dir, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out_webp)), exist_ok=True)
    if args.verify_dir:
        os.makedirs(args.verify_dir, exist_ok=True)

    body_raw = Image.open(args.body).convert("RGBA")
    w, h = body_raw.size
    body = key_and_despill_smooth(body_raw)
    body.save(os.path.join(args.layers_dir, "01_body_clean.png"))

    rw, rh = args.width, args.height
    sx, sy = rw / float(w), rh / float(h)
    body_s = body.resize((rw, rh), Image.Resampling.LANCZOS)

    patch_s = None
    px0_s = py0_s = 0
    if args.blink:
        blink_raw = Image.open(args.blink).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
        blink_full = key_and_despill_smooth(blink_raw)
        ex0, ey0, ex1, ey1 = (int(w * args.eye_box[0]), int(h * args.eye_box[1]), int(w * args.eye_box[2]), int(h * args.eye_box[3]))
        pw, ph = max(2, ex1 - ex0), max(2, ey1 - ey0)
        mask = Image.new("L", (pw, ph), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([int(pw * 0.04), int(ph * 0.12), int(pw * 0.44), int(ph * 0.90)], fill=255)
        md.ellipse([int(pw * 0.56), int(ph * 0.12), int(pw * 0.96), int(ph * 0.90)], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(radius=max(2.0, ph * 0.10)))
        eye_crop = blink_full.crop((ex0, ey0, ex1, ey1)).convert("RGBA")
        ea = np.minimum(np.array(eye_crop.split()[3], dtype=np.float32), np.array(mask, dtype=np.float32))
        eye_crop.putalpha(Image.fromarray(ea.astype(np.uint8), mode="L"))
        ep_arr = np.array(eye_crop, dtype=np.uint8)
        ep_arr[ep_arr[..., 3] == 0, :3] = 0
        eye_patch = Image.fromarray(ep_arr, mode="RGBA")
        eye_patch.save(os.path.join(args.layers_dir, "04_eyes_blink_patch.png"))
        patch_s = eye_patch.resize((max(1, int(pw * sx)), max(1, int(ph * sy))), Image.Resampling.LANCZOS)
        px0_s, py0_s = int(round(ex0 * sx)), int(round(ey0 * sy))
        if args.verify_dir:
            bchk = make_checker(pw, ph, cell=8)
            bchk.alpha_composite(eye_patch)
            bchk.convert("RGB").resize((pw * 3, ph * 3), Image.Resampling.NEAREST).save(os.path.join(args.verify_dir, "verify_blink_patch.png"))

    prop_s = pcx_s = pcy_s = None
    if args.prop:
        prop_raw = Image.open(args.prop).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
        prop = key_and_despill_smooth(prop_raw)
        prop.save(os.path.join(args.layers_dir, "02_prop_only.png"))
        pb = prop.getbbox()
        if pb:
            pc = prop.crop(pb)
            prop_s = pc.resize((max(1, int(pc.width * sx)), max(1, int(pc.height * sy))), Image.Resampling.LANCZOS)
            pcx_s, pcy_s = ((pb[0] + pb[2]) / 2.0) * sx, ((pb[1] + pb[3]) / 2.0) * sy

    vfx_s = vcx_s = vcy_s = None
    if args.vfx:
        vfx_raw = Image.open(args.vfx).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
        vfx = key_and_despill_smooth(vfx_raw)
        vfx.save(os.path.join(args.layers_dir, "03_vfx_only.png"))
        vb = vfx.getbbox()
        if vb:
            vc = vfx.crop(vb)
            vfx_s = vc.resize((max(1, int(vc.width * sx)), max(1, int(vc.height * sy))), Image.Resampling.LANCZOS)
            vcx_s, vcy_s = ((vb[0] + vb[2]) / 2.0) * sx, ((vb[1] + vb[3]) / 2.0) * sy

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    span = max(0.1, args.feet_y - 0.30)
    wt_body = np.clip((args.feet_y * rh - yy) / (span * rh), 0.0, 1.0)
    wt_body = wt_body * wt_body * (3.0 - 2.0 * wt_body)

    bust_cx, bust_cy = args.bust_center[0] * rw, args.bust_center[1] * rh
    wt_bust = np.exp(-(((xx - bust_cx) / (0.115 * rw)) ** 2 + ((yy - bust_cy) / (0.072 * rh)) ** 2))
    # Fade hair sway in ONLY below the rigid head/horns zone so horns stay locked to the skull!
    wt_below_head = np.clip((yy - args.rigid_head_y * rh) / (0.08 * rh), 0.0, 1.0)
    wt_below_head = wt_below_head * wt_below_head * (3.0 - 2.0 * wt_below_head)
    wt_hair = np.clip(np.abs(xx - 0.51 * rw) / (0.28 * rw), 0.0, 1.0) * wt_body * wt_below_head

    dur_ms = max(16, int(round(1000.0 / max(1, args.fps))))
    bs = args.bust_strength
    frames = []

    for i in range(args.frames):
        t = i / float(args.frames)
        phase = t * 2.0 * math.pi

        frame_body = body_s.copy()
        if patch_s is not None:
            blink_amt = max(0.0, 1.0 - abs(t - 0.62) / 0.045)
            if blink_amt > 0.01:
                p_cur = patch_s.copy()
                pa = np.array(p_cur.split()[3], dtype=np.float32) * blink_amt
                p_cur.putalpha(Image.fromarray(pa.astype(np.uint8), mode="L"))
                frame_body.alpha_composite(p_cur, (px0_s, py0_s))

        src_arr = np.array(frame_body, dtype=np.uint8)
        breath = math.sin(phase)
        bust_lag = math.sin(phase - 0.55) + 0.22 * math.sin(phase * 2.0 - 0.4)
        bust_expand = 0.5 * (math.sin(phase - 0.25) + 1.0)

        dy = breath * 6.5 * wt_body + bust_lag * (9.5 * bs) * wt_bust
        dx = math.sin(phase - 0.6) * 2.4 * wt_hair - (xx - bust_cx) * (0.048 * bs * bust_expand * wt_bust)
        dy_exp = -(yy - bust_cy) * (0.042 * bs * bust_expand * wt_bust)

        canvas = Image.fromarray(bilinear_warp_premul(src_arr, xx + dx, yy + dy + dy_exp), mode="RGBA")

        if vfx_s is not None:
            s_bob = math.sin(phase - 1.1) * 15.0
            s_rot = math.sin(phase) * 9.0
            s_scl = 1.0 + 0.08 * math.sin(phase * 2.0)
            sc = vfx_s.resize((max(1, int(round(vfx_s.width * s_scl))), max(1, int(round(vfx_s.height * s_scl)))), Image.Resampling.BICUBIC).rotate(s_rot, resample=Image.Resampling.BICUBIC, expand=True)
            canvas.alpha_composite(sc, (int(round(vcx_s - sc.width / 2.0)), int(round(vcy_s - sc.height / 2.0 + s_bob))))

        if prop_s is not None:
            c_bob = math.sin(phase - 0.6) * 18.0
            c_rot = -math.sin(phase) * 4.5
            cc = prop_s.rotate(c_rot, resample=Image.Resampling.BICUBIC, expand=True)
            canvas.alpha_composite(cc, (int(round(pcx_s - cc.width / 2.0)), int(round(pcy_s - cc.height / 2.0 + c_bob))))

        frames.append(canvas)

    frames[0].save(args.out_webp, format="WEBP", save_all=True, append_images=frames[1:], duration=dur_ms, loop=0, quality=96, method=4, exact=False)

    if args.verify_dir:
        cx0, cy0, cx1, cy1 = int(rw * 0.30), int(rh * 0.01), int(rw * 0.72), int(rh * 0.42)
        chk = make_checker(cx1 - cx0, cy1 - cy0)
        chk.alpha_composite(frames[args.frames // 4].crop((cx0, cy0, cx1, cy1)))
        chk.convert("RGB").save(os.path.join(args.verify_dir, "verify_smooth_mid.png"))

    print(f"LAYERS -> {args.layers_dir}")
    print(f"WEBP -> {args.out_webp} ({rw}x{rh}, {args.frames} frames, {os.path.getsize(args.out_webp)/(1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
