"""tile_check.py <picture> [--quad x0,y0,x1,y1,x2,y2,x3,y3] [--box x0,y0,x1,y1] [--out sheet.jpg]
Does a floor, wall or ground visibly repeat? Finds the shift at which the picture best matches itself.
Best input: straight down on an empty floor, at least 4 texture sizes wide. A play-camera frame works with --quad: the corners
of one flat floor rectangle, far-left, far-right, near-right, near-left (pixels). --box crops a straight picture.
--cam x,y,z,tx,ty,tz,fov [--ground z] [--size cm] flattens a frame from a known Unreal camera: the most reliable for a game frame.
OK under 0.30, LOOK 0.30 to 0.45, REPEATS over 0.45. Exit 0 / 0 / 1; 2 = could not measure. --selftest checks the checker."""
import sys, argparse, numpy as np, cv2

def score(im, lo=.05, hi=.5):
    """best match with itself at a shift of 5% to 50% of the picture: (score, dx, dy, map)"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); h, w = g.shape[:2]; tot = 0; n0 = 0
    for c in range(3):
        a = g[..., c]; a = a - cv2.GaussianBlur(a, (0, 0), max(h, w) * .06)          # slow light falloff is not a repeat
        a = cv2.GaussianBlur(a, (0, 0), 1.2); s = cv2.GaussianBlur(a * a, (0, 0), max(h, w) * .06) ** .5
        a = a / (s + 1.0)                                                             # same weight in light and shade
        a -= a.mean(); F = np.fft.rfft2(a, (2 * h, 2 * w)); r = np.fft.irfft2(F * np.conj(F), (2 * h, 2 * w))
        k = 1. if c == 0 else .5; tot = tot + k * r; n0 += k * (a * a).sum()
    r = np.fft.fftshift(tot); cy, cx = h, w; R = r[cy - h // 2:cy + h // 2 + 1, cx - w // 2:cx + w // 2 + 1].copy()
    yy, xx = np.mgrid[-(h // 2):h // 2 + 1, -(w // 2):w // 2 + 1]
    R /= n0 * (1 - np.abs(yy) / h) * (1 - np.abs(xx) / w)                             # fair for the smaller overlap
    d = np.hypot(yy / h, xx / w); M = np.where((d > lo) & (d < hi) & (yy >= 0), R, -1); i = np.unravel_index(M.argmax(), M.shape)
    return float(M[i]), int(xx[i]), int(yy[i]), R

def flat(im, quad, box, W=900):
    if quad:
        q = np.float32(quad).reshape(4, 2); return cv2.warpPerspective(im, cv2.getPerspectiveTransform(q, np.float32([[0, 0], [W, 0], [W, W], [0, W]])), (W, W))
    if box: x0, y0, x1, y1 = map(int, box); im = im[y0:y1, x0:x1]
    s = W / max(im.shape[:2]); return cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im

def from_cam(im, cam, ground=0., size=0., W=900):
    """flatten the ground plane z=ground seen by a known camera: x,y,z, target x,y,z, horizontal fov (Unreal: cm, z up). Returns the picture and its size in cm"""
    h, w = im.shape[:2]; P, T, fov = np.array(cam[:3]), np.array(cam[3:6]), cam[6]; f = (T - P) / np.linalg.norm(T - P)
    r = np.cross([0, 0, 1.], f); r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-3 else np.array([0, 1., 0]); u = np.cross(f, r); k = w / 2 / np.tan(np.radians(fov) / 2)
    hit = lambda px, py: (lambda d: P + d * (ground - P[2]) / d[2] if d[2] < -1e-4 else None)(f * k + r * (px - w / 2) - u * (py - h / 2))
    g = np.array([f[0], f[1]]); g = g / np.linalg.norm(g) if np.linalg.norm(g) > 1e-3 else np.array([1., 0]); s = np.array([r[0], r[1]]); s /= np.linalg.norm(s)
    bot = hit(w / 2, h * .97); near = (bot[:2] - P[:2]) @ g; half = min((hit(w * .98, h * .97)[:2] - P[:2]) @ s, 1e9); size = size or 2 * half   # widest square that starts at the bottom edge
    c = [P[:2] + g * (near + a * size) + s * b * size / 2 for a, b in ((1, -1), (1, 1), (0, 1), (0, -1))]
    pr = lambda q: (lambda v: (w / 2 + k * (v @ r) / (v @ f), h / 2 - k * (v @ u) / (v @ f)))(np.array([q[0], q[1], ground]) - P)
    q = np.float32([pr(a) for a in c]); return cv2.warpPerspective(im, cv2.getPerspectiveTransform(q, np.float32([[0, 0], [W, 0], [W, W], [0, W]])), (W, W), flags=cv2.INTER_AREA), size

def verdict(s): return "REPEATS" if s > .45 else "LOOK" if s > .30 else "OK"

def selftest():
    rng = np.random.default_rng(3); up = lambda n, s: cv2.resize(rng.random((n, n, 3)).astype(np.float32), (s, s), interpolation=cv2.INTER_CUBIC)
    t = up(24, 180); same = np.tile(t, (5, 5, 1)); free = up(120, 900); mix = same * .3 + free * .7
    light = same * np.linspace(.35, 1, 900)[None, :, None]; bad = 0
    for n, im, want in (("tiled", same, "REPEATS"), ("tiled, uneven light", light, "REPEATS"), ("no repeat", free, "OK"), ("repeat broken up 70%", mix, ("OK", "LOOK"))):
        s = score(np.uint8(np.clip(im, 0, 1) * 255))[0]; ok = verdict(s) in want if isinstance(want, tuple) else verdict(s) == want; bad += not ok
        print(f"{'pass' if ok else 'FAIL'}  {n}: {s:.2f} {verdict(s)}")
    return bad

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("image", nargs="?"); p.add_argument("--quad"); p.add_argument("--box"); p.add_argument("--cam"); p.add_argument("--ground", type=float, default=0); p.add_argument("--size", type=float, default=0); p.add_argument("--out"); p.add_argument("--selftest", action="store_true"); a = p.parse_args()
    if a.selftest: sys.exit(1 if selftest() else 0)
    im = cv2.imdecode(np.fromfile(a.image, np.uint8), cv2.IMREAD_COLOR) if a.image else None
    if im is None: print("NOT MEASURED: cannot read", a.image); sys.exit(2)
    N = lambda s: [float(v) for v in s.split(",")] if s else None; cm = 0; f = flat(im, N(a.quad), N(a.box))
    if a.cam: f, cm = from_cam(im, N(a.cam), a.ground, a.size)
    if min(f.shape[:2]) < 200 or f.std() < 2: print("NOT MEASURED: too small or one flat colour"); sys.exit(2)
    s, dx, dy, R = score(f); v = verdict(s); print(f"{v}  match {s:.2f} at a shift of {abs(dx)/f.shape[1]:.0%} across, {dy/f.shape[0]:.0%} down the measured area" + (f" = every {np.hypot(dx / f.shape[1], dy / f.shape[0]) * cm / 100:.1f} m" if cm else ""))
    if a.out:
        g = f.copy(); h, w = g.shape[:2]; c = (w // 2 - dx // 2, h // 2 - dy // 2); b = max(40, int(np.hypot(dx, dy) * .35))
        for q, col in ((c, (0, 255, 255)), ((c[0] + dx, c[1] + dy), (0, 255, 255))): cv2.rectangle(g, (q[0] - b, q[1] - b), (q[0] + b, q[1] + b), col, 3)
        cv2.putText(g, f"{v} {s:.2f}: the two boxes match", (12, 34), 0, 1, (0, 0, 0), 5); cv2.putText(g, f"{v} {s:.2f}: the two boxes match", (12, 34), 0, 1, (255, 255, 255), 2)
        cv2.imencode(".jpg", g)[1].tofile(a.out)
    sys.exit(1 if v == "REPEATS" else 0)
