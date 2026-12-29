#!/usr/bin/env python3
"""Compare a puppet rig (Spine, Unity 2D Animation, any cut-out rig) with a reference clip, frame by frame.

python compare_rig.py --ref REF_FRAMES_DIR --rig RIG_FRAMES_DIR --output out/idle [--height 900] [--tiles 8]

Both folders hold transparent PNG frames of the SAME loop, sorted by name, whole figure visible. Counts may differ (nearest phase is used).
The reference is moved and scaled ONCE for the whole clip (camera placement). It is never aligned per frame: that would hide drift.
Writes OUT_strip.png (reference / rig / outlines, blue = reference, red = rig) and OUT.json. Needs numpy and opencv-python."""
import argparse, glob, json, os
import cv2
import numpy as np


def load(folder):
    files = sorted(glob.glob(os.path.join(folder, "*.png")))
    if not files:
        raise SystemExit(f"ERROR: no PNG frames in {folder}")
    out = []
    for f in files:
        a = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_UNCHANGED)  # fromfile: works with non-ASCII paths
        if a is None or a.ndim != 3 or a.shape[2] != 4:
            raise SystemExit(f"ERROR: {f} has no transparency")
        a = a.astype(np.float32)
        a[..., :3] *= a[..., 3:] / 255
        out.append(a)
    return out


def feet(frames):  # clip-wide height, ground line and middle, so the first guess is close
    m = np.max([f[..., 3] for f in frames], 0) > 128
    y, x = np.where(m)
    return y.max() - y.min() + 1, y.max(), (x.min() + x.max()) / 2


def place(a, k, fx, fy, size):
    w, h = size
    return cv2.warpAffine(a, np.float32([[k, 0, w / 2 - fx * k], [0, k, h * .97 - fy * k]]), size, flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


mask = lambda q: q[..., 3] > 128
iou = lambda a, b: float((mask(a) & mask(b)).sum() / max(1, (mask(a) | mask(b)).sum()))
edge = lambda q: cv2.morphologyEx(mask(q).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ref", required=True); p.add_argument("--rig", required=True); p.add_argument("--output", required=True)
    p.add_argument("--height", type=int, default=900); p.add_argument("--tiles", type=int, default=8)
    a = p.parse_args()
    ref, rig = load(a.ref), load(a.rig)
    n = len(ref)
    rig = [rig[round(i * len(rig) / n) % len(rig)] for i in range(n)]
    size = (int(a.height * .8), a.height)
    h, fy, fx = feet(rig); body = a.height * .9; B = [place(q, body / h, fx, fy, size) for q in rig]
    h, fy, fx = feet(ref); v = [body / h, fx, fy]; idx = range(0, n, max(1, n // 6))
    score = lambda v: np.mean([iou(place(ref[i], *v, size), B[i]) for i in idx])
    best = score(v)
    for st in (8, 4, 2, 1, .5):  # one shared shift + scale for the whole clip
        moved = True
        while moved:
            moved = False
            for j, d in ((0, v[0] * st * .002), (1, st / v[0]), (2, st / v[0])):
                for s in (1, -1):
                    t = list(v); t[j] += s * d; c = score(t)
                    if c > best + 1e-5:
                        v, best, moved = t, c, True
    A = [place(q, *v, size) for q in ref]
    m = [iou(x, y) for x, y in zip(A, B)]
    gap = [float(cv2.distanceTransform((~edge(x)).astype(np.uint8), cv2.DIST_L2, 5)[edge(y)].mean()) / body * 100 for x, y in zip(A, B)]
    top = a.height * .97 - body
    res = dict(outline_match_mean=round(float(np.mean(m)), 3), outline_match_worst=round(min(m), 3), worst_frame=int(np.argmin(m)), outline_gap_percent_of_height=round(float(np.mean(gap)), 2), bands=[])
    print(f"outline match: mean {np.mean(m):.3f}, worst {min(m):.3f} (frame {int(np.argmin(m))}); mean gap between outlines {np.mean(gap):.2f}% of body height")
    for i in range(6):  # sideways travel of six height bands, top to bottom
        y0, y1 = int(top + body * i / 6), int(top + body * (i + 1) / 6)
        c = [np.array([np.where(mask(q)[y0:y1])[1].mean() if mask(q)[y0:y1].any() else np.nan for q in F]) for F in (A, B)]
        ok = ~np.isnan(c[0] + c[1]); c = [x[ok] for x in c]
        if len(c[0]) < 3:
            continue
        r = float(np.corrcoef(*c)[0, 1]) if min(np.ptp(c[0]), np.ptp(c[1])) > .3 else None
        res["bands"].append(dict(band=i + 1, ref_travel_px=round(float(np.ptp(c[0])), 1), rig_travel_px=round(float(np.ptp(c[1])), 1), same_path=None if r is None else round(r, 2)))
        print(f"band {i + 1}/6: travel ref {np.ptp(c[0]):5.1f} px, rig {np.ptp(c[1]):5.1f} px, same path {'-' if r is None else round(r, 2)}")
    bg = np.array([138, 122, 110], np.float32)
    on = lambda q: (q[..., :3] + bg * (1 - q[..., 3:] / 255)).clip(0, 255).astype(np.uint8)

    def lines(x, y):
        o = np.full((size[1], size[0], 3), 235, np.uint8); o[edge(x)] = (230, 110, 40); o[edge(y)] = (40, 40, 230); return o
    ks = [round(i * (n - 1) / max(1, a.tiles - 1)) for i in range(a.tiles)]
    small = lambda im: cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    strip = np.vstack([np.hstack([small(f(k)) for k in ks]) for f in (lambda k: on(A[k]), lambda k: on(B[k]), lambda k: lines(A[k], B[k]))])
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    cv2.imencode(".png", strip)[1].tofile(a.output + "_strip.png")
    json.dump(res, open(a.output + ".json", "w"), indent=1)
    print("wrote", a.output + "_strip.png")


if __name__ == "__main__":
    main()
