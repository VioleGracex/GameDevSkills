"""annotate_2d.py - species-aware 2D contact sheet builder, auto boundary checker, and red-pen annotator.

Usage:
  python annotate_2d.py grid --input hero.gif --species humanoid_chibi [--cols 4] [--margin-px 8] [--ground-y 0.90] [--loop] --output out_sheet.png
  python annotate_2d.py grid --input sheet.png --sheet-cols 4 --sheet-rows 2 --species multi_limbed_insectoid --output out_sheet.png
  python annotate_2d.py grid --input frames_dir/ --species amorphous_slime --output out_sheet.png
  python annotate_2d.py tile --sheet out_sheet.png --marks out_sheet.marks.json --col 2 --row 0 --output tile_2_0.png
  python annotate_2d.py draw --sheet out_sheet.png --marks out_sheet.marks.json [--manual my_marks.json] [--drop-kind ground_drift] --output out_issues.png

Dependencies: Pillow (pip install pillow).
"""
import argparse
import glob
import json
import math
import os
import sys

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageSequence
except ImportError:
    sys.exit("ERROR: Pillow missing. Install with: pip install pillow")

RED = (235, 25, 25)
CYAN = (40, 200, 220)
AMBER = (245, 175, 35)
SPECIES_CHOICES = (
    "humanoid_chibi",
    "humanoid_full",
    "humanoid_winged_tailed",
    "quadruped",
    "avian_winged",
    "serpentine_naga",
    "amorphous_slime",
    "multi_limbed_insectoid",
    "mechanical_construct",
    "mixed",
)


STYLE_CHOICES = (
    "exaggerated_cartoon",
    "monstrous_zombie",
    "anime_stylized",
    "chibi",
    "chibi_sd",
    "chibi_classic",
    "chibi_tall",
    "pixel_art",
    "realistic",
)


def load_font(sz):
    for name in ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def load_frames(path, sheet_cols=None, sheet_rows=None):
    if os.path.isdir(path):
        files = sorted(
            f for f in glob.glob(os.path.join(path, "*"))
            if os.path.splitext(f)[1].lower() in (".png", ".webp", ".jpg", ".jpeg")
        )
        if not files:
            sys.exit(f"ERROR: No image files found in folder: {path}")
        return [Image.open(f).convert("RGBA") for f in files], [os.path.basename(f) for f in files]

    if not os.path.isfile(path):
        sys.exit(f"ERROR: Input path not found: {path}")

    im = Image.open(path)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".gif", ".webp") and getattr(im, "is_animated", False):
        frames = [f.convert("RGBA").copy() for f in ImageSequence.Iterator(im)]
        labels = [f"f{i}" for i in range(len(frames))]
        return frames, labels

    rgba = im.convert("RGBA")
    if sheet_cols and sheet_rows:
        w, h = rgba.size
        cw, ch = w // sheet_cols, h // sheet_rows
        frames, labels = [], []
        idx = 0
        for r in range(sheet_rows):
            for c in range(sheet_cols):
                crop = rgba.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
                frames.append(crop)
                labels.append(f"f{idx}")
                idx += 1
        return frames, labels

    return [rgba], [os.path.basename(path)]


def foreground_bbox(im, bg_tol=18, alpha_thr=16):
    """Find tight bbox of visible sprite pixels using alpha, falling back to corner color diff."""
    a = im.split()[3]
    a_min, a_max = a.getextrema()
    if a_min < 250:
        mask = a.point(lambda v: 255 if v >= alpha_thr else 0)
        return mask.getbbox(), mask

    # Opaque image fallback: compare to top-left corner pixel
    bg = Image.new("RGBA", im.size, im.getpixel((0, 0)))
    diff = ImageChops.difference(im.convert("RGB"), bg.convert("RGB")).convert("L")
    mask = diff.point(lambda v: 255 if v > bg_tol else 0)
    return mask.getbbox(), mask


def make_checker(w, h, cell=16):
    bg = Image.new("RGBA", (w, h), (38, 40, 46, 255))
    d = ImageDraw.Draw(bg)
    alt = (48, 50, 58, 255)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=alt)
    return bg


def is_full_bleed(im, alpha_thr=16):
    """True when image has no significant transparent border (e.g., CG, splash art, opaque portrait)."""
    a = im.split()[3]
    a_min, _ = a.getextrema()
    if a_min >= 250:
        return True
    w, h = im.size
    corners = [im.getpixel((0, 0))[3], im.getpixel((w - 1, 0))[3], im.getpixel((0, h - 1))[3], im.getpixel((w - 1, h - 1))[3]]
    return all(c >= alpha_thr for c in corners)


def detect_mode(path, requested_mode, sheet_cols=None, sheet_rows=None, loop=False):
    if requested_mode in ("static", "anim"):
        return requested_mode
    if sheet_cols and sheet_rows:
        return "anim"
    if loop:
        return "anim"
    if os.path.isfile(path):
        ext = os.path.splitext(path)[1].lower()
        if ext in (".gif", ".webp"):
            im = Image.open(path)
            if getattr(im, "is_animated", False):
                return "anim"
        return "static"
    # Folder heuristic: mixed asset names (avatar/chibi/waistup/fullbody/splash/cg/portrait) -> static
    if os.path.isdir(path):
        names = [os.path.basename(f).lower() for f in glob.glob(os.path.join(path, "*"))]
        static_hits = sum(1 for n in names if any(k in n for k in ("avatar", "waistup", "fullbody", "splash", "cg", "portrait", "chibi", "card")))
        if static_hits >= 2:
            return "static"
        return "anim"
    return "static"


def cmd_grid(args):
    frames, labels = load_frames(args.input, args.sheet_cols, args.sheet_rows)
    mode = detect_mode(args.input, args.mode, args.sheet_cols, args.sheet_rows, args.loop)
    n = len(frames)
    cols = args.cols or max(1, min(4, math.ceil(math.sqrt(n))))
    rows = math.ceil(n / cols)

    src_w = max(f.width for f in frames)
    src_h = max(f.height for f in frames)
    scale = min(1.0, args.max_tile / max(src_w, src_h)) if args.max_tile else 1.0
    tw = max(64, int(round(src_w * scale)))
    th = max(64, int(round(src_h * scale)))

    sheet = Image.new("RGBA", (cols * tw, rows * th), (24, 24, 28, 255))
    marks = []
    f_stamp = load_font(max(13, min(22, th // 22)))
    margin = args.margin_px if mode == "anim" else (args.margin_px if args.margin_px else 0)

    for i, (fr, lbl) in enumerate(zip(frames, labels)):
        c, r = i % cols, i // cols
        x0, y0 = c * tw, r * th
        tile = make_checker(tw, th, cell=max(12, min(24, tw // 20)))

        # Center frame inside tile preserving aspect ratio
        if fr.size != (tw, th):
            fit_scale = min(tw / fr.width, th / fr.height)
            nw, nh = max(1, int(round(fr.width * fit_scale))), max(1, int(round(fr.height * fit_scale)))
            resized = fr.resize((nw, nh), Image.Resampling.NEAREST if args.pixel_art else Image.Resampling.LANCZOS)
            ox, oy = (tw - nw) // 2, (th - nh) // 2
            tile.alpha_composite(resized, (ox, oy))
            eval_img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
            eval_img.alpha_composite(resized, (ox, oy))
            src_bounds = (ox, oy, ox + nw, oy + nh)
        else:
            tile.alpha_composite(fr)
            eval_img = fr
            src_bounds = (0, 0, tw, th)

        bbox, _ = foreground_bbox(eval_img)
        ov = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Auto edge-clip checks apply to animation frames (static portraits/CGs intentionally touch borders)
        check_edges = mode == "anim" and margin > 0

        # Draw margin guide only for anim frames or transparent static cutouts
        if check_edges:
            sx0, sy0, sx1, sy1 = src_bounds if mode == "static" else (0, 0, tw, th)
            d.rectangle([sx0 + margin, sy0 + margin, sx1 - margin - 1, sy1 - margin - 1], outline=CYAN + (90,), width=1)

        # Draw optional ground line (anim mode only)
        if mode == "anim" and args.ground_y is not None:
            gy = int(round(args.ground_y * th))
            d.line([0, gy, tw, gy], fill=AMBER + (180,), width=2)

        # Auto checks
        mark_ref = {"frame": i} if mode == "anim" else {"asset": lbl}
        if bbox is None:
            marks.append({
                "kind": "empty_frame",
                "key": "empty_frame",
                **mark_ref,
                "tile": [c, r],
                "box": [x0 + tw * 0.25, y0 + th * 0.25, x0 + tw * 0.75, y0 + th * 0.75],
                "text": "EMPTY IMAGE\nno visible pixels" if mode == "static" else "EMPTY FRAME\nno visible pixels",
            })
        else:
            bx0, by0, bx1, by1 = bbox
            if check_edges:
                sx0, sy0, sx1, sy1 = src_bounds if mode == "static" else (0, 0, tw, th)
                if bx0 < sx0 + margin:
                    marks.append({
                        "kind": "edge_clip",
                        "key": "edge_clip|left",
                        **mark_ref,
                        "tile": [c, r],
                        "box": [x0 + sx0, y0 + max(sy0, (by0 + by1) / 2 - 40), x0 + sx0 + max(margin * 3, 28), y0 + min(sy1, (by0 + by1) / 2 + 40)],
                        "text": "EDGE CLIP (left)\nmargin breached",
                    })
                if by0 < sy0 + margin:
                    marks.append({
                        "kind": "edge_clip",
                        "key": "edge_clip|top",
                        **mark_ref,
                        "tile": [c, r],
                        "box": [x0 + max(sx0, (bx0 + bx1) / 2 - 40), y0 + sy0, x0 + min(sx1, (bx0 + bx1) / 2 + 40), y0 + sy0 + max(margin * 3, 28)],
                        "text": "EDGE CLIP (top)\nmargin breached",
                    })
                if bx1 > sx1 - margin:
                    marks.append({
                        "kind": "edge_clip",
                        "key": "edge_clip|right",
                        **mark_ref,
                        "tile": [c, r],
                        "box": [x0 + sx1 - max(margin * 3, 28), y0 + max(sy0, (by0 + by1) / 2 - 40), x0 + sx1, y0 + min(sy1, (by0 + by1) / 2 + 40)],
                        "text": "EDGE CLIP (right)\nmargin breached",
                    })
                if by1 > sy1 - margin:
                    marks.append({
                        "kind": "edge_clip",
                        "key": "edge_clip|bottom",
                        **mark_ref,
                        "tile": [c, r],
                        "box": [x0 + max(sx0, (bx0 + bx1) / 2 - 40), y0 + sy1 - max(margin * 3, 28), x0 + min(sx1, (bx0 + bx1) / 2 + 40), y0 + sy1],
                        "text": "EDGE CLIP (bottom)\nmargin breached",
                    })

            if mode == "anim" and args.ground_y is not None:
                gy = int(round(args.ground_y * th))
                tol_px = max(6, int(round(args.ground_tol * th)))
                if abs(by1 - gy) > tol_px:
                    state = "FLOATING" if by1 < gy else "SINKING"
                    delta = abs(by1 - gy)
                    marks.append({
                        "kind": "ground_drift",
                        "key": f"ground_drift|{state}",
                        **mark_ref,
                        "tile": [c, r],
                        "box": [x0 + max(0, bx0), y0 + max(0, min(by1, gy) - 18), x0 + min(tw, bx1), y0 + min(th, max(by1, gy) + 18)],
                        "text": f"{state}\n{delta}px off ground line",
                    })

        # Tile border & top stamp strip
        strip_h = max(24, f_stamp.size + 10)
        d.rectangle([0, 0, tw, strip_h], fill=(15, 16, 22, 195))
        d.text((8, 4), f"{lbl}  [{c},{r}]", fill=(255, 255, 255, 255), font=f_stamp)
        d.rectangle([0, 0, tw - 1, th - 1], outline=(70, 72, 82, 255), width=1)

        tile.alpha_composite(ov)
        sheet.alpha_composite(tile, (x0, y0))

    # Optional loop seam check (anim mode only)
    if mode == "anim" and args.loop and n >= 2:
        f0 = frames[0].resize((tw, th), Image.Resampling.BILINEAR)
        fl = frames[-1].resize((tw, th), Image.Resampling.BILINEAR)
        diff = ImageChops.difference(f0.convert("RGB"), fl.convert("RGB")).convert("L")
        hist = diff.histogram()
        total = tw * th
        mean_diff = sum(v * cnt for v, cnt in enumerate(hist)) / max(1, total)
        if mean_diff > args.loop_threshold:
            c, r = (n - 1) % cols, (n - 1) // cols
            x0, y0 = c * tw, r * th
            marks.append({
                "kind": "loop_snap",
                "key": "loop_snap",
                "frame": n - 1,
                "tile": [c, r],
                "box": [x0 + tw * 0.2, y0 + th * 0.2, x0 + tw * 0.8, y0 + th * 0.8],
                "text": f"LOOP SNAP\ndelta {mean_diff:.1f} vs f0",
            })

    spec = None
    if args.spec:
        with open(args.spec, encoding="utf-8") as fh:
            spec = json.load(fh)
        # Allow spec.json to supply defaults when not overridden on CLI
        species = args.species or spec.get("species")
        style = args.style or spec.get("style", "exaggerated_cartoon")
    else:
        species = args.species
        style = args.style or "exaggerated_cartoon"
    if not species:
        sys.exit("ERROR: --species is required (or provide it inside --spec JSON).")

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    sheet.convert("RGB").save(args.output)

    marks_path = os.path.splitext(args.output)[0] + ".marks.json"
    title = args.title or f"{os.path.basename(args.input)}  [mode: {mode} | species: {species} | style: {style}]"
    payload = {
        "title": title,
        "mode": mode,
        "species": species,
        "style": style,
        "tile_px": tw,
        "tile_w": tw,
        "tile_h": th,
        "cols": cols,
        "rows": rows,
        "count": n,
        "marks": marks,
    }
    if spec is not None:
        payload["spec"] = spec
    with open(marks_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)

    counts = {}
    for m in marks:
        counts[m["kind"]] = counts.get(m["kind"], 0) + 1
    noun = "images" if mode == "static" else "frames"
    print(f"GRID [{mode}]: {n} {noun} ({cols}x{rows}, {tw}x{th}px) -> {args.output}")
    print(f"MARKS: {marks_path}")
    print(f"FINDINGS: {counts if counts else 'none (still inspect every tile by eye!)'}")


def load_marks(path, default_w, default_h):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    tw = data.get("tile_w", data.get("tile_px", default_w))
    th = data.get("tile_h", data.get("tile_px", default_h))
    out = []
    for m in data.get("marks", []):
        m = dict(m)
        if "at" in m and "tile" in m:
            c, r = m["tile"]
            x, y = m["at"]
            rad = m.get("r", min(tw, th) * 0.09)
            m["box"] = [c * tw + x - rad, r * th + y - rad, c * tw + x + rad, r * th + y + rad]
        if "box" not in m:
            sys.exit(f"ERROR: mark missing box or tile+at: {m}")
        if "tile" not in m:
            cx = (m["box"][0] + m["box"][2]) / 2
            cy = (m["box"][1] + m["box"][3]) / 2
            m["tile"] = [int(cx // tw), int(cy // th)]
        out.append(m)
    return data, tw, th, out


def merge_marks(marks):
    keep = []
    for m in marks:
        cx = (m["box"][0] + m["box"][2]) / 2
        cy = (m["box"][1] + m["box"][3]) / 2
        r = max(m["box"][2] - m["box"][0], m["box"][3] - m["box"][1]) / 2
        dup = None
        for k in keep:
            if k["tile"] == m["tile"] and k.get("kind", k["text"]) == m.get("kind", m["text"]):
                kx = (k["box"][0] + k["box"][2]) / 2
                ky = (k["box"][1] + k["box"][3]) / 2
                if math.hypot(cx - kx, cy - ky) < 1.5 * r:
                    dup = k
                    break
        if dup:
            dup["box"] = [
                min(dup["box"][0], m["box"][0]),
                min(dup["box"][1], m["box"][1]),
                max(dup["box"][2], m["box"][2]),
                max(dup["box"][3], m["box"][3]),
            ]
        else:
            keep.append(m)
    return keep


def overlaps(a, b, pad=4):
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])


def cmd_draw(args):
    im = Image.open(args.sheet).convert("RGB")
    w, h = im.size
    meta, tw, th, marks = load_marks(args.marks, 512, 512)
    if args.manual:
        marks += load_marks(args.manual, tw, th)[3]
    if args.drop_kind:
        marks = [m for m in marks if m.get("kind") not in args.drop_kind]
    marks = merge_marks(marks)

    for m in marks:
        m.setdefault("key", m["text"])

    nums = {}
    first_text = {}
    nxt = 1
    for m in marks:
        if "n" in m:
            nums[m["key"]] = m["n"]
    for m in sorted(marks, key=lambda x: (x["tile"][1], x["tile"][0])):
        first_text.setdefault(m["key"], m["text"])
        if m["key"] not in nums:
            while nxt in nums.values():
                nxt += 1
            nums[m["key"]] = nxt

    bar_h = max(40, min(th, tw) // 13)
    canvas = Image.new("RGB", (w, h + bar_h), (150, 20, 20))
    canvas.paste(im, (0, bar_h))
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    f_lbl = load_font(max(13, min(tw, th) // 32))
    f_hdr = load_font(max(18, bar_h * 6 // 10))
    lw = max(3, min(tw, th) // 150)

    header = args.title or meta.get("title", os.path.basename(args.sheet))
    ImageDraw.Draw(canvas).text((12, (bar_h - f_hdr.size) // 2), header, fill="white", font=f_hdr)

    taken = []
    for m in marks:
        x0, y0, x1, y1 = m["box"]
        ell = [x0, y0 + bar_h, x1, y1 + bar_h]
        taken.append(ell)
        d.ellipse(ell, fill=RED + (55,))
        d.ellipse(ell, outline=RED + (255,), width=lw)

    seen_on_tile = {}
    for m in marks:
        x0, y0, x1, y1 = m["box"]
        ell = [x0, y0 + bar_h, x1, y1 + bar_h]
        c, r = m["tile"]
        tl = [c * tw, r * th + bar_h, (c + 1) * tw, (r + 1) * th + bar_h]

        num = nums[m["key"]]
        tile_key = (c, r)
        txt = f"{num}. {m['text']}" if num not in seen_on_tile.get(tile_key, set()) else str(num)
        seen_on_tile.setdefault(tile_key, set()).add(num)

        if args.notes == "side":  # only a number badge on the art; the text goes in the column beside it
            t = str(num)
            br = f_lbl.size * 0.85
            bx = min(max((ell[0] + ell[2]) / 2 + (ell[2] - ell[0]) * 0.36 + br, br), w - br)
            by = max((ell[1] + ell[3]) / 2 - (ell[3] - ell[1]) * 0.36 - br, bar_h + br)
            d.ellipse([bx - br, by - br, bx + br, by + br], fill=RED + (255,), outline=(255, 255, 255, 255), width=2)
            d.text((bx, by), t, fill="white", font=f_lbl, anchor="mm")
            continue

        tb = d.multiline_textbbox((0, 0), txt, font=f_lbl, spacing=3)
        cw, ch = tb[2] - tb[0] + 16, tb[3] - tb[1] + 14
        cx, cy = (ell[0] + ell[2]) / 2, (ell[1] + ell[3]) / 2

        best = None
        step_x = max(8, tw // 36)
        step_y = max(8, th // 36)
        top_pad = max(26, th // 14) + 4
        for gy in range(int(tl[1]) + top_pad, max(int(tl[1]) + top_pad + 1, int(tl[3] - ch - 4)), step_y):
            for gx in range(int(tl[0]) + 4, max(int(tl[0]) + 5, int(tl[2] - cw - 4)), step_x):
                cand = [gx, gy, gx + cw, gy + ch]
                if any(overlaps(cand, t) for t in taken):
                    continue
                dist = math.hypot(gx + cw / 2 - cx, gy + ch / 2 - cy)
                if best is None or dist < best[0]:
                    best = (dist, cand)

        box = best[1] if best else [tl[0] + 4, tl[1] + top_pad, tl[0] + 4 + cw, tl[1] + top_pad + ch]
        taken.append(box)
        d.rectangle(box, fill=(20, 20, 20, 235), outline=RED + (255,), width=2)
        d.multiline_text((box[0] + 8, box[1] + 6), txt, fill="white", font=f_lbl, spacing=3)

        rx, ry = (ell[2] - ell[0]) / 2, (ell[3] - ell[1]) / 2
        sx = min(max(cx, box[0]), box[2])
        sy = min(max(cy, box[1]), box[3])
        ang = math.atan2(sy - cy, sx - cx)
        ex, ey = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        if math.hypot(sx - ex, sy - ey) > 12:
            d.line([sx, sy, ex, ey], fill=RED + (255,), width=lw)
            b = math.atan2(ey - sy, ex - sx)
            head = lw * 5
            d.polygon(
                [
                    (ex, ey),
                    (ex - head * math.cos(b - 0.45), ey - head * math.sin(b - 0.45)),
                    (ex - head * math.cos(b + 0.45), ey - head * math.sin(b + 0.45)),
                ],
                fill=RED + (255,),
            )

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    final = Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB")
    if args.notes == "side":
        import textwrap
        f_n = load_font(max(18, min(tw, th) // 28))
        col = max(420, int(f_n.size * 22))
        wide = Image.new("RGB", (final.width + col, final.height), (28, 28, 32))
        wide.paste(final, (0, 0))
        dn = ImageDraw.Draw(wide)
        y = 16
        for key, n in sorted(nums.items(), key=lambda kv: kv[1]):
            if key not in first_text:
                continue
            t = "\n".join(textwrap.wrap(first_text[key], int((col - f_n.size * 2 - 32) / (f_n.size * 0.6))))
            dn.text((final.width + 16, y), str(n), fill=RED, font=f_n)
            dn.multiline_text((final.width + 16 + f_n.size * 2, y), t, fill="white", font=f_n, spacing=4)
            y = dn.multiline_textbbox((0, y), t, font=f_n, spacing=4)[3] + 18
        final = wide
    final.save(args.output)

    rows = {}
    for m in marks:
        num = nums[m["key"]]
        if "asset" in m:
            where = f"{m['asset']} [{m['tile'][0]},{m['tile'][1]}]"
        elif "frame" in m:
            where = f"f{m['frame']} [{m['tile'][0]},{m['tile'][1]}]"
        else:
            where = f"tile [{m['tile'][0]},{m['tile'][1]}]"
        rows.setdefault(num, [first_text[m["key"]], set()])[1].add(where)

    md_lines = [
        f"# {header}",
        "",
        f"- **Mode:** `{meta.get('mode', 'unspecified')}`",
        f"- **Species profile:** `{meta.get('species', 'unspecified')}`",
        f"- **Art style:** `{meta.get('style', 'unspecified')}`",
        f"- **Total marks:** {len(marks)} ({len(rows)} distinct fault{'s' if len(rows) != 1 else ''})",
        "",
        "| # | Fault | Seen in |",
        "|---|---|---|",
    ]
    if rows:
        for n in sorted(rows):
            desc = rows[n][0].replace("\n", " - ")
            where = ", ".join(sorted(rows[n][1]))
            md_lines.append(f"| {n} | {desc} | {where} |")
    else:
        md_lines.append("| - | no faults marked | - |")

    spec = meta.get("spec")
    if spec:
        md_lines += [
            "",
            "## Expected Character Spec & Trait Checklist",
            f"- **Character:** {spec.get('name', 'unspecified')}",
            f"- **Race:** {spec.get('race', 'MISSING INFO')}",
            f"- **Humanoid:** `{spec.get('humanoid', 'MISSING INFO')}`",
            f"- **Chibi tier:** `{spec.get('chibi_tier', 'n/a')}`",
            f"- **Expected limb count:** `{spec.get('limb_count', 'MISSING INFO')}`",
            "",
            "| Trait | Expected | Status (review by eye) |",
            "|---|---|---|",
        ]
        for k, v in (spec.get("expected_traits") or {}).items():
            md_lines.append(f"| `{k}` | {v} | [ ] Verified |")
        if spec.get("forbidden_traits"):
            md_lines += ["", "**Forbidden / must-not-appear defects:** " + ", ".join(spec["forbidden_traits"])]

    md_path = os.path.splitext(args.output)[0] + ".md"
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(md_lines) + "\n")

    print(f"Success: {len(marks)} marks, {len(rows)} distinct faults -> {args.output}")
    print(f"Fix list -> {md_path}")


def cmd_tile(args):
    im = Image.open(args.sheet)
    tw, th = args.tile_px, args.tile_px
    if args.marks:
        with open(args.marks, encoding="utf-8") as fh:
            meta = json.load(fh)
        tw = meta.get("tile_w", meta.get("tile_px", tw))
        th = meta.get("tile_h", meta.get("tile_px", th))
    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    im.crop((args.col * tw, args.row * th, (args.col + 1) * tw, (args.row + 1) * th)).save(args.output)
    print(f"Success: tile [{args.col},{args.row}] -> {args.output}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("grid", help="Build a numbered contact sheet + auto marks from a GIF, sprite sheet, or folder.")
    g.add_argument("--input", required=True, help="Path to .gif, animated .webp, sprite sheet image, static image, or folder.")
    g.add_argument("--mode", choices=("auto", "static", "anim"), default="auto", help="static = portraits/cards/CGs (no loop/ground checks); anim = GIF/sprite sheet/frames; auto detects.")
    g.add_argument("--species", choices=SPECIES_CHOICES, help="Species profile name (or set in --spec JSON).")
    g.add_argument("--style", choices=STYLE_CHOICES, help="Art style profile (default: spec.style or exaggerated_cartoon).")
    g.add_argument("--spec", help="Optional character expectation spec JSON (race, humanoid, expected_traits, forbidden_traits).")
    g.add_argument("--cols", type=int, help="Columns in output grid (default: auto up to 4).")
    g.add_argument("--sheet-cols", type=int, help="Source sprite-sheet columns (if input is a flat sprite sheet).")
    g.add_argument("--sheet-rows", type=int, help="Source sprite-sheet rows (if input is a flat sprite sheet).")
    g.add_argument("--max-tile", type=int, default=512, help="Max width/height per tile (0 to keep original size).")
    g.add_argument("--margin-px", type=int, default=8, help="Safety margin in px for edge-clip detection (0 to disable).")
    g.add_argument("--ground-y", type=float, help="Normalized ground line Y (0.0=top, 1.0=bottom, e.g. 0.90).")
    g.add_argument("--ground-tol", type=float, default=0.06, help="Allowed ground drift as fraction of tile height.")
    g.add_argument("--loop", action="store_true", help="Check loop seam difference between last frame and frame 0.")
    g.add_argument("--loop-threshold", type=float, default=18.0, help="Mean grayscale delta above which loop_snap fires.")
    g.add_argument("--pixel-art", action="store_true", help="Use nearest-neighbor scaling for pixel art.")
    g.add_argument("--title", help="Custom header title.")
    g.add_argument("--output", required=True, help="Output contact-sheet PNG path.")
    g.set_defaults(func=cmd_grid)

    d = sub.add_parser("draw", help="Draw red-pen annotations and write numbered .md fix list.")
    d.add_argument("--sheet", required=True)
    d.add_argument("--marks", required=True)
    d.add_argument("--manual", help="Optional manual marks JSON.")
    d.add_argument("--drop-kind", nargs="*", help="Auto mark kinds judged false (e.g. ground_drift).")
    d.add_argument("--notes", choices=["on", "side"], default="on", help="'side' = numbers on the art, notes in a column beside it (use with 5+ marks on one tile).")
    d.add_argument("--title", help="Custom header bar title.")
    d.add_argument("--output", required=True)
    d.set_defaults(func=cmd_draw)

    t = sub.add_parser("tile", help="Crop one tile at full size for eye review.")
    t.add_argument("--sheet", required=True)
    t.add_argument("--marks")
    t.add_argument("--tile-px", type=int, default=512)
    t.add_argument("--col", type=int, required=True)
    t.add_argument("--row", type=int, required=True)
    t.add_argument("--output", required=True)
    t.set_defaults(func=cmd_tile)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
