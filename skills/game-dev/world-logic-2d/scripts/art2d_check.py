"""art2d_check.py sprites <folder|png...> | seam <png> [--axis x|y|both] | selftest
sprites: gap under the feet, cut-off sides, mixed pixel sizes in a set of transparent PNGs (one object per picture).
seam: does a looping layer or tile join up with itself. Marks say where to look; the eye decides.
Exit 0 = nothing marked, 1 = something to look at, 2 = could not measure."""
import sys, argparse, collections, numpy as np, cv2
from pathlib import Path

def load(p):
    im = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_UNCHANGED)
    if im is None: return None
    if im.dtype != np.uint8: im = (im / 257).astype(np.uint8)
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    return im

def pixel_size(im):
    """how many screen pixels one drawn pixel covers (1 = smooth or full-size art)"""
    a = im.astype(np.int16)
    if im.shape[2] == 4: a = a * (im[..., 3:] > 0)
    xs = np.flatnonzero(np.abs(np.diff(a, axis=1)).max(2).any(0)) + 1; ys = np.flatnonzero(np.abs(np.diff(a, axis=0)).max(2).any(1)) + 1
    if len(xs) < 4 or len(ys) < 4: return 0                       # too plain to tell
    for k in range(16, 1, -1):                                    # colour changes sit on a k grid, whatever its offset
        if all(np.bincount(v % k).max() == len(v) for v in (xs, ys)): return k
    return 1

def sprite(im):
    if im.shape[2] != 4: return None
    m = im[..., 3] > 40; h, w = m.shape
    if not m.any() or m.mean() > .97: return None
    top, bot = np.flatnonzero(m.any(1))[[0, -1]]; tall = bot - top + 1
    L, R = np.flatnonzero(m.any(0))[[0, -1]]; R = w - 1 - R; free = lambda v, n: v > max(1, .05 * n)      # trimmed pictures touch every edge: normal
    def flat(e): q = np.diff(np.flatnonzero(np.diff(np.r_[0, e.astype(int), 0])))[::2]; return len(q) and q.max() > max(3, .12 * len(e))
    cut = [n for n, e, ok in (("top", m[0], free(L, w) and free(R, w)), ("left", m[:, 0], free(R, w)), ("right", m[:, -1], free(L, w))) if ok and flat(e)]
    return dict(gap=int(h - 1 - bot), tall=int(tall), cut=cut, px=pixel_size(im))

def seam(im, axis):
    """step across the join compared with the normal steps between neighbouring lines (1 = the same as inside)"""
    a = im.astype(np.float32); a = a[..., :3] * (a[..., 3:] / 255) if a.shape[2] == 4 else a
    if axis == "y": a = a.transpose(1, 0, 2)
    d = np.abs(np.diff(a, axis=1)).mean((0, 2)); j = float(np.abs(a[:, 0] - a[:, -1]).mean())
    return j, j / max(float(np.percentile(d, 95)), 1.)

def run_sprites(paths):
    files = [f for p in map(Path, paths) for f in (sorted(p.rglob("*.png")) if p.is_dir() else [p])]; got = {}; skip = []
    for f in files:
        im = load(f); r = sprite(im) if im is not None else None
        if r: got[f] = r
        else: skip.append(f.name)
    if not got: print("NOT MEASURED: no transparent PNG with one object in it"); return 2
    sizes = collections.Counter(r["px"] for r in got.values() if r["px"]); usual = sizes.most_common(1)[0][0] if sizes else 0; n = 0
    for f, r in got.items():
        w = []
        if r["gap"] > max(2, .03 * r["tall"]): w.append(f"{r['gap']} px empty under it ({r['gap'] / r['tall']:.0%} of its height): floats if placed by the image bottom")
        if r["cut"]: w.append("cut off at the " + ", ".join(r["cut"]))
        if len(sizes) > 1 and r["px"] and r["px"] != usual: w.append(f"pixel size {r['px']}, the set uses {usual}")
        if w: n += 1; print(f"LOOK  {f.name}: " + "; ".join(w))
    print(f"{len(got)} sprites, {n} to look at" + (f", {len(skip)} skipped (no transparency, empty or unreadable): {', '.join(skip[:6])}" if skip else "")); return 1 if n else 0

def run_seam(path, axis):
    im = load(path)
    if im is None or min(im.shape[:2]) < 8: print("NOT MEASURED: cannot read", path); return 2
    bad = 0
    for x in ("x", "y") if axis == "both" else (axis,):
        j, r = seam(im, x); b = r > 1.5 and j > 3; bad |= b
        print(f"{'SEAM' if b else 'OK'}  {'left to right' if x == 'x' else 'top to bottom'}: step at the join is {r:.1f}x a strong step inside")
    return int(bad)

def selftest():
    rng = np.random.default_rng(5); bad = 0
    def t(n, ok): nonlocal bad; bad += not ok; print("pass" if ok else "FAIL", n)
    def spr(gap=0, left=20, k=1):
        s = np.zeros((100, 80, 4), np.uint8); s[20:100 - gap, left:60] = 255; s[20:100 - gap, left:60, :3] = rng.integers(0, 255, (80 - gap, 60 - left, 3)); return np.kron(s, np.ones((k, k, 1), np.uint8))
    a = sprite(spr()); t("clean sprite", a["gap"] == 0 and not a["cut"] and a["px"] == 1)
    t("gap under the feet", sprite(spr(gap=12))["gap"] == 12); t("cut-off side", sprite(spr(left=0))["cut"] == ["left"])
    c = np.zeros((90, 90, 4), np.uint8); cv2.circle(c, (45, 45), 45, (90, 120, 200, 255), -1); t("tightly trimmed sprite is not cut", not sprite(c)["cut"])
    t("pixel size 4", sprite(spr(k=4))["px"] == 4); t("pixel size 3, shifted", pixel_size(spr(k=3)[1:, 2:]) == 3)
    x = np.linspace(0, 2 * np.pi, 400, endpoint=False); loop = np.repeat(np.repeat((127 + 100 * np.sin(x))[None, :, None], 200, 0), 3, 2).astype(np.uint8)
    t("layer that loops", seam(loop, "x")[1] < 1.5); t("layer with a seam", seam(loop[:, :300], "x")[1] > 1.5); return int(bad > 0)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True)
    q = s.add_parser("sprites"); q.add_argument("paths", nargs="+"); q = s.add_parser("seam"); q.add_argument("image"); q.add_argument("--axis", choices=("x", "y", "both"), default="x"); s.add_parser("selftest")
    a = p.parse_args(); sys.exit(selftest() if a.c == "selftest" else run_sprites(a.paths) if a.c == "sprites" else run_seam(a.image, a.axis))
