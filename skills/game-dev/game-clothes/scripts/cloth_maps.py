"""Tileable procedural cloth maps (numpy + PIL), made by us: CC0, ship them in asset-library.
From ExampleGame's sc_puff_tex.py (ExampleGame v3-v5, accepted).

Run:  python cloth_maps.py --out <Game>/asset-library/Textures/Original/<Hero> --prefix <Hero> [Kind ...]
Writes <out>/T_<prefix><Kind>_N.png (OpenGL normal, green up; tick "Flip Green Channel" in UE) and
T_<prefix><Kind>_M.png (linear mask: R occlusion, G roughness offset around 0.5, B colour variation around 0.5)
for Kind = Wool (fulled twill broadcloth), Braid (woven metal galloon), Hair (combed wig strands, strands run
along U), Lace (V 0..0.6 fine linen, 0.6..1 openwork lace border with picots at the edge), Linen (plain weave),
WigLock (v4, T-139: four combed locks across V per tile, strands along U, deep warm-grey grooves at V = k/4 that
line up with the sculpted lock grooves of Tools/sc_puff_v4.py) and Felt (v4: fulled hat felt).
All tile in U and V except Lace, which tiles in U only.
  python Tools/sc_puff_tex.py [Kind ...]     (no kinds: all of them; every map is seeded, so reruns are identical)
"""
import sys
import os
import numpy as np
from PIL import Image, ImageDraw

_a = sys.argv[1:]
def _opt(name, default):
    if name in _a:
        i = _a.index(name)
        v = _a[i + 1]
        del _a[i:i + 2]
        return v
    return default
OUT = _opt("--out", "cloth_maps_out")
PREFIX = _opt("--prefix", "Cloth")
S = int(_opt("--size", "1024"))
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(int(_opt("--seed", "1745")))
ONLY = set(_a)


def fnoise(lo, hi, aniso=(1.0, 1.0), seed=None):
    """Tileable band-passed noise in -1..1 (FFT filter of white noise). aniso stretches frequencies (u, v)."""
    r = np.random.default_rng(seed) if seed is not None else rng
    w = r.standard_normal((S, S))
    fy = np.fft.fftfreq(S)[:, None] * S * aniso[1]
    fx = np.fft.fftfreq(S)[None, :] * S * aniso[0]
    f = np.sqrt(fx * fx + fy * fy)
    filt = np.exp(-(f / hi) ** 2) * (1.0 - np.exp(-(f / max(lo, 1e-3)) ** 2))
    n = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    return n / (np.abs(n).max() + 1e-9)


def blur(a, sigma):
    fy = np.fft.fftfreq(S)[:, None]
    fx = np.fft.fftfreq(S)[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def norm01(a):
    return (a - a.min()) / (a.max() - a.min() + 1e-9)


def weave(n_threads, twill=True, seed=0):
    """Height of a woven cloth: twill 2/2 (diagonal) or plain 1/1, threads with random thickness."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float64)
    tx, ty = xx * n_threads / S, yy * n_threads / S
    i, j = np.floor(tx).astype(int), np.floor(ty).astype(int)
    u, v = tx - i, ty - j
    top = ((i + j) % 4 < 2) if twill else ((i + j) % 2 == 0)
    warp_k = 0.75 + 0.25 * r.random(n_threads)
    weft_k = 0.75 + 0.25 * r.random(n_threads)
    hw = np.sin(np.pi * u) ** 0.6 * (0.8 + 0.2 * np.sin(np.pi * v)) * warp_k[i % n_threads]
    hf = np.sin(np.pi * v) ** 0.6 * (0.8 + 0.2 * np.sin(np.pi * u)) * weft_k[j % n_threads]
    return np.where(top, hw, hf * 0.92)


def fibres(count, lmin, lmax, width=1, seed=3):
    """Short random wool fibres drawn on a wrapped canvas."""
    r = np.random.default_rng(seed)
    im = Image.new("F", (S, S), 0.0)
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = r.random() * S, r.random() * S
        a = r.random() * np.pi
        ln = lmin + (lmax - lmin) * r.random()
        dx, dy = np.cos(a) * ln, np.sin(a) * ln
        val = 0.4 + 0.6 * r.random()
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                d.line([(x + ox, y + oy), (x + dx + ox, y + dy + oy)], fill=val, width=width)
    return blur(np.asarray(im, dtype=np.float64), 0.7)


def normal_from(h, strength, wrap_v=True):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    if wrap_v:
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    else:
        dy = np.gradient(h, axis=0)
    # Image rows run downward, so +V (OpenGL green up) is -row.
    nx, ny, nz = -dx * strength, dy * strength, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / ln, ny / ln, nz / ln], -1)


def save(kind, h, strength, ao, rough, colv, wrap_v=True):
    if ONLY and kind not in ONLY:
        return
    n = normal_from(h, strength, wrap_v)
    Image.fromarray(((n * 0.5 + 0.5) * 255).round().clip(0, 255).astype(np.uint8), "RGB").save(OUT + "/T_%s%s_N.png" % (PREFIX, kind))
    m = np.stack([ao, rough, colv], -1)
    Image.fromarray((m * 255).round().clip(0, 255).astype(np.uint8), "RGB").save(OUT + "/T_%s%s_M.png" % (PREFIX, kind))
    print("wrote", kind, "h", round(float(h.min()), 3), round(float(h.max()), 3))


# Wool: fulled 2/2 twill broadcloth, 48 threads per tile (tile = 10 cm in the game: ~2 mm threads), felted by a
# blur, covered in short fibres, with a soft cloudy mottle.
wv = blur(weave(48, True, 11), 1.6)
fb = fibres(9000, 4, 14, 1, 5)
mott = fnoise(1.0, 6.0, seed=21)
h = 0.55 * norm01(wv) + 0.35 * norm01(fb) + 0.10 * mott
save("Wool", h * 6.0, 1.0,
     0.72 + 0.28 * norm01(blur(wv, 1.0)),
     0.5 + 0.18 * mott - 0.10 * norm01(fb) + 0.05,
     0.5 + 0.10 * mott + 0.06 * (norm01(fb) - 0.5) + 0.05 * (norm01(wv) - 0.5))

# Braid: a woven metal galloon, herringbone of raised cords in 8 bands, plus fine bullion bumps.
yy, xx = np.mgrid[0:S, 0:S].astype(np.float64) / S
band = np.floor(yy * 8)
d = np.where(band % 2 == 0, 1.0, -1.0)
ph = ((xx + d * yy) * 24) % 1.0
cord = np.sin(np.pi * ph) ** 0.5
edge = np.sin(np.pi * ((yy * 8) % 1.0)) ** 0.35
bump = fnoise(40, 120, seed=31)
h = cord * edge + 0.12 * bump
save("Braid", h * 7.0, 1.0, 0.55 + 0.45 * norm01(cord * edge), 0.5 - 0.15 * cord * edge + 0.08 * bump,
     0.5 + 0.12 * (cord * edge - 0.5) + 0.05 * bump)

# Hair: combed strands running along U (horizontal in the image), gathered in 14 bundles with grooves between.
streak = fnoise(2.0, 160.0, aniso=(14.0, 1.0), seed=41)
fine = fnoise(60.0, 300.0, aniso=(10.0, 1.0), seed=43)
warp = fnoise(1.0, 3.0, seed=45) * 0.012
vv = (yy + warp) % 1.0
bundles = 0.5 + 0.5 * np.cos(2 * np.pi * vv * 14)
groove = norm01(bundles) ** 0.6
h = 0.45 * groove + 0.40 * norm01(streak) + 0.15 * norm01(fine)
save("Hair", h * 9.0, 1.0, 0.62 + 0.38 * groove, 0.5 + 0.10 * (0.5 - groove) + 0.08 * streak,
     0.5 + 0.10 * (groove - 0.5) + 0.07 * streak)

# Linen: fine plain weave (shirt, cravat, gloves).
lw = blur(weave(96, False, 13), 0.8)
lf = fnoise(6.0, 40.0, seed=51)
h = 0.75 * norm01(lw) + 0.25 * norm01(lf)
save("Linen", h * 4.0, 1.0, 0.78 + 0.22 * norm01(lw), 0.5 + 0.08 * lf, 0.5 + 0.05 * lf)

# Lace: linen inside (V < 0.6), openwork border outside: a net of small holes, a row of raised rings
# (flower motifs) on a corded outline, and picots at the scalloped edge. V runs from the image bottom (inner)
# to the top (edge), as Blender and Unreal read UVs.
v = 1.0 - yy          # 0 inner .. 1 edge
u = xx
lace_t = np.clip((v - 0.56) / 0.05, 0, 1)
net = (0.5 + 0.5 * np.cos(2 * np.pi * u * 64)) * (0.5 + 0.5 * np.cos(2 * np.pi * v * 40))
holes = np.clip(1.0 - net * 1.6, 0, 1)           # 1 on the threads, 0 in the holes
mu = (u * 8) % 1.0 - 0.5
mv = (v - 0.77) / 0.125 * 0.5
rr = np.sqrt(mu * mu + mv * mv)
ring = np.exp(-((rr - 0.30) / 0.05) ** 2) + 0.8 * np.exp(-(rr / 0.09) ** 2)
petal = np.exp(-((rr - 0.18) / 0.05) ** 2) * (0.5 + 0.5 * np.cos(np.arctan2(mv, mu) * 6))
cord_line = np.exp(-((v - 0.62) / 0.008) ** 2) + np.exp(-((v - 0.93) / 0.008) ** 2)
pu = (u * 32) % 1.0 - 0.5
picot = np.exp(-((pu / 0.18) ** 2 + ((v - 0.965) / 0.02) ** 2))
motif = np.clip(ring + petal + cord_line + picot, 0, 1.2)
lace_h = 0.35 * holes + motif
inner_h = 0.75 * norm01(lw) + 0.25 * norm01(lf)
h = inner_h * (1 - lace_t) + lace_h * lace_t
ao = (0.78 + 0.22 * norm01(lw)) * (1 - lace_t) + (0.50 + 0.50 * np.clip(0.45 * holes + motif, 0, 1)) * lace_t
save("Lace", h * 5.0, 1.0, ao, 0.5 + 0.05 * lf, 0.5 + 0.06 * (np.clip(motif, 0, 1) - 0.4) * lace_t, wrap_v=False)

# WigLock (v4): four combed locks across V per tile (lock edges at V = 0, .25, .5, .75), strands along U. Each lock
# is a rounded bundle with its own brightness; the grooves between locks are deep and warm grey (occlusion), so the
# combed sections read at 3 m in shade. The sculpted grooves of the cap, curls and queue sit at the same V.
yy, xx = np.mgrid[0:S, 0:S].astype(np.float64) / S
V = 1.0 - yy
warp = fnoise(1.0, 3.0, aniso=(1.0, 1.0), seed=61) * 0.008
q = (V * 4 + warp * 4) % 1.0
li = np.floor((V * 4) % 4).astype(int)
lock = np.sin(np.pi * q).clip(0, 1) ** 0.55
sub = 0.5 + 0.5 * np.cos(2 * np.pi * q * 3 + 0.8 * li)            # three strand bundles inside each lock
streak = fnoise(2.0, 160.0, aniso=(16.0, 1.0), seed=63)
fine = fnoise(60.0, 320.0, aniso=(12.0, 1.0), seed=65)
lockv = np.array([0.35, -0.55, 0.10, -0.20])[li]
h = 0.50 * lock + 0.12 * sub * lock + 0.28 * norm01(streak) + 0.10 * norm01(fine)
save("WigLock", h * 8.0, 1.0,
     0.28 + 0.72 * lock ** 0.8 * (0.9 + 0.1 * sub),
     0.5 + 0.12 * (0.5 - lock) + 0.07 * streak,
     0.5 + 0.13 * lockv * lock + 0.09 * streak + 0.05 * (sub - 0.5) + 0.10 * (lock - 0.6))

# Felt (v4): fulled wool hat felt, no weave: dense short fibres and a soft cloudy mottle. Tile = 5 cm.
ff = fibres(26000, 3, 9, 1, 71)
fm = fnoise(2.0, 10.0, seed=73)
fg = fnoise(30.0, 140.0, seed=75)
h = 0.55 * norm01(ff) + 0.25 * norm01(fg) + 0.20 * fm
save("Felt", h * 3.0, 1.0, 0.82 + 0.18 * norm01(blur(ff, 1.5)), 0.5 + 0.12 * fm - 0.06 * norm01(ff),
     0.5 + 0.10 * fm + 0.04 * (norm01(ff) - 0.5))


# ---- Knit, KnitRib, NeedleFelt (16 Dec, LayDownTheSpear style test): chunky craft knit and needle felt, so the
# stitches and the felt fuzz read at first-person play distance. Knit tile = 10 cm with 8 x 9 stitches (1.25 cm wide).
def knit(wales, courses, rib=0, seed=81):
    """Stockinette: each stitch is a V of two plump plied legs leaning in, rows overlapping like real knitting.
    rib > 0: every rib-th wale column is a purl (sunk, horizontal bumps), for ribbed cuffs and hems."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float64)
    tx, ty = xx * wales / S, yy * courses / S
    i, j = np.floor(tx).astype(int), np.floor(ty).astype(int)
    h = np.zeros((S, S))
    tw = fnoise(1.0, 4.0, seed=seed + 1) * 0.06            # yarn wobble
    k = 0.85 + 0.15 * r.random((courses + 2, wales + 2))   # stitch-to-stitch plumpness
    for dj in (-1, 0, 1):                                  # legs from the rows above and below overlap this cell
        v = ty - (j + dj) + tw
        u = tx - i
        jj = (j + dj) % courses
        for di in (-1, 0, 1):
          for side, cx, ang in ((0, 0.32, 0.50), (1, 0.68, -0.50)):   # legs meet at the bottom of the V (image y down)
            du, dv = u - cx - di, v - 0.55
            ca, sa = np.cos(ang), np.sin(ang)
            a = du * ca - dv * sa                          # across the leg
            b = du * sa + dv * ca                          # along the leg
            e = (a / 0.25) ** 2 + (b / 0.62) ** 2
            dome = np.sqrt(np.clip(1.0 - e, 0, 1))
            ply = 0.5 + 0.5 * np.cos(2 * np.pi * (b * 5.5 + a * 2.2))   # twisted plies across the leg
            leg = dome * (0.82 + 0.18 * ply) * k[jj, (i + di) % wales]
            h = np.maximum(h, leg - 0.08 * (dj != 0))
    if rib:
        h = np.where((i % rib) == (rib - 1), 0.40 * h, h)      # purl wales sink between the knit wales
    return h


kh = knit(8, 9)
kf = fibres(5000, 3, 10, 1, 83)
km = fnoise(1.0, 5.0, seed=85)
h = 0.78 * kh + 0.16 * norm01(kf) + 0.06 * km
save("Knit", h * 10.0, 1.0,
     0.35 + 0.65 * np.clip(kh * 1.3, 0, 1) ** 0.7,                     # deep gaps between stitches
     0.5 + 0.10 * km - 0.08 * norm01(kf) + 0.06,
     0.5 + 0.10 * (kh - 0.5) + 0.06 * km + 0.04 * (norm01(kf) - 0.5))

rh = knit(8, 9, rib=2, seed=87)
save("KnitRib", (0.82 * rh + 0.18 * norm01(kf)) * 10.0, 1.0,
     0.30 + 0.70 * np.clip(rh * 1.3, 0, 1) ** 0.7,
     0.5 + 0.10 * km + 0.06, 0.5 + 0.10 * (rh - 0.5) + 0.06 * km)

# NeedleFelt: craft needle felt, not hat felt: soft lumps from the needle, dense curly fibres, small pills and
# stray loose fibres on top. Tile = 10 cm.
lumps = fnoise(1.5, 5.0, seed=91)
curl = fibres(30000, 2, 7, 1, 93)
stray = fibres(700, 14, 40, 1, 95)
pills = np.clip(fnoise(18.0, 40.0, seed=97) - 0.55, 0, 1)
h = 0.32 * norm01(lumps) + 0.42 * norm01(curl) + 0.14 * norm01(stray) + 0.12 * norm01(pills)
save("NeedleFelt", h * 5.0, 1.0,
     0.70 + 0.30 * norm01(blur(curl, 2.0) + 0.6 * lumps),
     0.5 + 0.14 * lumps - 0.08 * norm01(curl) + 0.08,
     0.5 + 0.12 * lumps + 0.05 * (norm01(curl) - 0.5) + 0.05 * norm01(stray))
