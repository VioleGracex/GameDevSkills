"""annotate.py - red-pen review markup on a colour sheet, plus the numbered fix list.

  python annotate.py draw --sheet S.jpg --marks S.marks.json [--manual my_marks.json] [--drop-kind self_clip] --output S_issues.png
  python annotate.py draw --image --sheet shot.png --manual shot.marks.json --output shot_issues.png   (any still picture: game frame, concept art, render)
  python annotate.py tile --sheet S.jpg --marks S.marks.json --col 1 --row 0 --output crop.png   (full-size crop of one tile, to judge before marking)

Marks (auto ones come from colorsheet.py; manual ones you write after judging the tiles):
  {"title": "...", "tile_px": 640, "marks": [
     {"text": "ELBOW FLARED OUT\\nhairpin bend", "tile": [col,row], "at": [x,y], "r": 60},      # tile-relative pixels (easiest)
     {"text": "...", "box": [x0,y0,x1,y1]},                                                  # or absolute sheet pixels
     {"n": 4, ...}  # optional fixed number; same text = same number on every tile
  ]}
Rules applied: marks of the same kind on the same tile within 1.5 radius are merged; each distinct fault text gets one number,
reused on every tile it shows; label cards are placed in free space inside the tile (never over another card or circle,
never off the tile), with an arrow to the circle when the card is not touching it.
Writes the PNG and <output>.md (numbered fix list: number, fault, tiles/frames where seen).
Needs Pillow (pip install pillow).
"""
import argparse, json, math, os, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("ERROR: Pillow missing: pip install pillow")

RED = (235, 25, 25)
def font(sz):
    for f in ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
        try: return ImageFont.truetype(f, sz)
        except OSError: pass
    return ImageFont.load_default()

def load_marks(path, tile_px):
    M = json.load(open(path, encoding="utf-8")); T = M.get("tile_px", tile_px); out = []
    for m in M.get("marks", []):
        m = dict(m)
        if "at" in m:   # tile-relative; without a tile the point is in whole-image pixels (still pictures)
            c, r = m.get("tile", [0, 0]); x, y = m["at"]; rad = m.get("r", T * .09)
            m["box"] = [c * T + x - rad, r * T + y - rad, c * T + x + rad, r * T + y + rad]
        if "box" not in m: sys.exit("ERROR: mark without box or tile+at: %s" % m)
        if "tile" not in m:
            cx = (m["box"][0] + m["box"][2]) / 2; cy = (m["box"][1] + m["box"][3]) / 2; m["tile"] = [int(cx // T), int(cy // T)]
        out.append(m)
    return M, T, out

def merge(marks):
    keep = []
    for m in marks:
        cx, cy = (m["box"][0] + m["box"][2]) / 2, (m["box"][1] + m["box"][3]) / 2; r = (m["box"][2] - m["box"][0]) / 2
        dup = None
        for k in keep:
            if k["tile"] == m["tile"] and k.get("kind", k["text"]) == m.get("kind", m["text"]):
                kx, ky = (k["box"][0] + k["box"][2]) / 2, (k["box"][1] + k["box"][3]) / 2
                if math.hypot(cx - kx, cy - ky) < 1.5 * r: dup = k; break
        if dup:   # grow the kept ellipse to cover both
            dup["box"] = [min(dup["box"][0], m["box"][0]), min(dup["box"][1], m["box"][1]), max(dup["box"][2], m["box"][2]), max(dup["box"][3], m["box"][3])]
        else: keep.append(m)
    return keep

def overlaps(a, b, pad=4): return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])

def cmd_draw(a):
    im = Image.open(a.sheet).convert("RGB"); W, H = im.size
    if a.image:   # any still picture (game screenshot, concept art, render): the whole image is one tile, marks in image pixels
        T = min(W, H); M, marks = {"title": a.title or os.path.basename(a.sheet)}, []
        for path in [x for x in (a.marks, a.manual) if x]:
            mm = load_marks(path, T); M.update({k: v for k, v in mm[0].items() if k == "title"}); marks += mm[2]
        for m in marks: m["tile"] = [0, 0]
    else:
        if not a.marks: sys.exit("ERROR: --marks is needed for a colour sheet (or pass --image for a still picture)")
        M, T, marks = load_marks(a.marks, 640)
        if a.manual: marks += load_marks(a.manual, T)[2]
    if a.drop_kind: marks = [m for m in marks if m.get("kind") not in a.drop_kind]
    marks = merge(marks)
    for m in marks: m.setdefault("key", m["text"])   # same fault = same key (auto: kind|who|part), whatever the measured value
    nums = {}; nxt = 1; first = {}
    for m in marks:
        if "n" in m: nums[m["key"]] = m["n"]
    for m in sorted(marks, key=lambda m: (m["tile"][1], m["tile"][0])):
        first.setdefault(m["key"], m["text"])
        if m["key"] not in nums:
            while nxt in nums.values(): nxt += 1
            nums[m["key"]] = nxt
    BAR = max(40, T // 14); canvas = Image.new("RGB", (W, H + BAR), (150, 20, 20)); canvas.paste(im, (0, BAR))
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    F = font(max(13, T // 34)); FT = font(max(18, BAR * 6 // 10)); LW = max(3, T // 160)
    ImageDraw.Draw(canvas).text((12, (BAR - FT.size) // 2), a.title or M.get("title", os.path.basename(a.sheet)), fill="white", font=FT)
    taken = []
    for m in marks:
        x0, y0, x1, y1 = m["box"]; e = [x0, y0 + BAR, x1, y1 + BAR]; taken.append(e)
        d.ellipse(e, fill=RED + (55,)); d.ellipse(e, outline=RED + (255,), width=LW)
    seen = {}
    for m in marks:
        x0, y0, x1, y1 = m["box"]; e = [x0, y0 + BAR, x1, y1 + BAR]; c, r = m["tile"]
        tl = [0, BAR, W, H + BAR] if a.image else [c * T, r * T + BAR, (c + 1) * T, (r + 1) * T + BAR]
        strip = 0 if a.image else T // 14
        n_ = nums[m["key"]]; txt = "%d. %s" % (n_, m["text"]) if n_ not in seen.get(tuple(m["tile"]), set()) else "%d" % n_
        seen.setdefault(tuple(m["tile"]), set()).add(n_)
        tb = d.multiline_textbbox((0, 0), txt, font=F, spacing=3); tw, th = tb[2] - tb[0] + 16, tb[3] - tb[1] + 14
        cx, cy = (e[0] + e[2]) / 2, (e[1] + e[3]) / 2; best = None
        for gy in range(int(tl[1]) + strip + 4, int(tl[3] - th - 4), max(8, T // 40)):   # skip the stamp strip at the tile top
            for gx in range(int(tl[0]) + 4, int(tl[2] - tw - 4), max(8, T // 40)):
                box = [gx, gy, gx + tw, gy + th]
                if any(overlaps(box, t) for t in taken): continue
                dist = math.hypot(gx + tw / 2 - cx, gy + th / 2 - cy)
                if best is None or dist < best[0]: best = (dist, box)
        if best is None: box = [tl[0] + 4, tl[1] + strip + 4, tl[0] + 4 + tw, tl[1] + strip + 4 + th]   # no free room: top-left of tile
        else: box = best[1]
        taken.append(box)
        d.rectangle(box, fill=(20, 20, 20, 235), outline=RED + (255,), width=2); d.multiline_text((box[0] + 8, box[1] + 6), txt, fill="white", font=F, spacing=3)
        rx, ry = (e[2] - e[0]) / 2, (e[3] - e[1]) / 2
        sx = min(max(cx, box[0]), box[2]); sy = min(max(cy, box[1]), box[3])
        ang = math.atan2(sy - cy, sx - cx); ex, ey = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        if math.hypot(sx - ex, sy - ey) > 12:
            d.line([sx, sy, ex, ey], fill=RED + (255,), width=LW); b = math.atan2(ey - sy, ex - sx); h = LW * 5
            d.polygon([(ex, ey), (ex - h * math.cos(b - .45), ey - h * math.sin(b - .45)), (ex - h * math.cos(b + .45), ey - h * math.sin(b + .45))], fill=RED + (255,))
    Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB").save(a.output)
    rows = {}
    for m in marks: rows.setdefault(nums[m["key"]], [first[m["key"]], set()])[1].add("f%s c%d" % (m.get("frame", "?"), m["tile"][0]) if "frame" in m else "tile %d,%d" % tuple(m["tile"]))
    md = ["# " + (a.title or M.get("title", "")), "", "| # | Fault (first value seen) | Seen in |", "|---|---|---|"]
    for n in sorted(rows): md.append("| %d | %s | %s |" % (n, rows[n][0].replace("\n", " - "), ", ".join(sorted(rows[n][1]))))
    if not rows: md.append("| - | no faults marked | - |")
    open(os.path.splitext(a.output)[0] + ".md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("Success: %d marks, %d distinct faults -> %s" % (len(marks), len(rows), a.output))

def cmd_tile(a):
    im = Image.open(a.sheet); T = json.load(open(a.marks, encoding="utf-8")).get("tile_px", 640) if a.marks else a.tile_px
    im.crop((a.col * T, a.row * T, (a.col + 1) * T, (a.row + 1) * T)).save(a.output); print("Success: tile -> " + a.output)

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
q = s.add_parser("draw"); q.add_argument("--sheet", required=True); q.add_argument("--marks"); q.add_argument("--manual"); q.add_argument("--image", action="store_true", help="a still picture (screenshot, concept, render), not a colour sheet: whole image = one tile, marks in image pixels")
q.add_argument("--drop-kind", nargs="*", help="auto mark kinds judged false (e.g. self_clip)"); q.add_argument("--title"); q.add_argument("--output", required=True); q.set_defaults(f=cmd_draw)
q = s.add_parser("tile"); q.add_argument("--sheet", required=True); q.add_argument("--marks"); q.add_argument("--tile-px", type=int, default=640)
q.add_argument("--col", type=int, required=True); q.add_argument("--row", type=int, required=True); q.add_argument("--output", required=True); q.set_defaults(f=cmd_tile)
a = p.parse_args()
try: a.f(a)
except FileNotFoundError as e: sys.exit("ERROR: %s" % e)
