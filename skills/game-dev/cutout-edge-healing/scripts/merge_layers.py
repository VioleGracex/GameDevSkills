#!/usr/bin/env python3
"""merge_layers.py - put an effect drawn alone on black over (and behind) a clean cut-out figure.

python merge_layers.py figure_cut.png effect_on_black.png out.png --at X Y --width W [--front mask.png] [--glow] [--opacity 0.95] [--like old_game_file.png --scale 1.5]

figure_cut   transparent PNG from cut.py (perfect-cutout)
effect       the effect alone on pure black
--at X Y     where the CENTRE of the effect picture goes, in pixels of the figure picture
--width W    width of the effect picture there, in the same pixels
--front      same size as the effect picture, white = passes in front of the figure, black = behind it. Without it everything is in front
--glow       light without a solid body (glow, fire, haze): brightness becomes coverage. Default: painted shapes with an ink line (water, ribbons, crystal)
--like       old picture of the same figure: the result gets the same place and proportions on a canvas of --scale times its size, measured from matching details
Prints what it measured. Exit 1 = the figure could not be matched, nothing saved.
"""
import argparse, sys
import cv2, numpy as np
from scipy.ndimage import distance_transform_edt

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('figure'); ap.add_argument('effect'); ap.add_argument('out')
ap.add_argument('--at', nargs=2, type=float, required=True); ap.add_argument('--width', type=float, required=True)
ap.add_argument('--front'); ap.add_argument('--glow', action='store_true'); ap.add_argument('--opacity', type=float, default=1.0)
ap.add_argument('--like'); ap.add_argument('--scale', type=float, default=1.0)
a = ap.parse_args()

def rgba(p):
    i = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if i is None or i.ndim != 3 or i.shape[2] != 4: sys.exit(f'{p}: needs a transparent PNG')
    return i.astype(np.float32) / 255
def pre(i): return np.dstack([i[..., :3] * i[..., 3:], i[..., 3]])
def gray(i): return ((i[..., :3] * i[..., 3:] + .5 * (1 - i[..., 3:])).mean(2) * 255).astype(np.uint8)

f = rgba(a.figure); H, W = f.shape[:2]
e = cv2.imread(a.effect, cv2.IMREAD_COLOR)
if e is None: sys.exit(f'{a.effect}: cannot read')
e = e.astype(np.float32) / 255
edge = max(np.median(e[:4]), np.median(e[-4:]), np.median(e[:, :4]), np.median(e[:, -4:]))
if edge > .04: sys.exit(f'{a.effect}: background is not black ({edge:.2f})')

# Black is empty. Painted shapes turn solid quickly so their dark ink line stays; glow keeps its brightness as coverage.
m = e.max(2)
cov = np.clip((m - .015) / .985, 0, 1) if a.glow else np.clip((m - .03) / .27, 0, 1)
col = np.clip(e / np.maximum(cov, .04)[..., None], 0, 1) * (cov > 0)[..., None]
if not a.glow:  # dust
    n, l, st, _ = cv2.connectedComponentsWithStats((cov > .3).astype(np.uint8))
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 40
    cov = cov * cv2.dilate(keep[l].astype(np.uint8), np.ones((5, 5), np.uint8))
fr = np.ones_like(cov)
if a.front:
    fr = cv2.imread(a.front, 0)
    if fr is None or fr.shape != cov.shape: sys.exit('--front needs the size of the effect picture')
    fr = cv2.GaussianBlur(fr.astype(np.float32) / 255, (0, 0), 1)

T = np.eye(3)  # figure -> output
OW, OH = W, H
if a.like:
    old = rgba(a.like); s = cv2.SIFT_create(5000)
    k1, d1 = s.detectAndCompute(gray(f), None); k2, d2 = s.detectAndCompute(gray(old), None)
    if d1 is None or d2 is None or len(k2) < 8: print('no match: too little detail'); sys.exit(1)
    q = [p[0] for p in cv2.BFMatcher().knnMatch(d1, d2, k=2) if len(p) == 2 and p[0].distance < .75 * p[1].distance]
    if len(q) < 12: print('no match:', len(q)); sys.exit(1)
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in q]), np.float32([k2[x.trainIdx].pt for x in q]), ransacReprojThreshold=4)
    if M is None or inl.sum() < 12: print('no match'); sys.exit(1)
    ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))); S = float(np.hypot(M[0, 0], M[1, 0])) * a.scale
    print(f'matched {int(inl.sum())} of {len(q)}, figure x{S:.3f}, turned {ang:.2f} deg')
    if abs(ang) > 1.5: print('turned too much, not the same pose'); sys.exit(1)
    if S > 1.02: print(f'WARNING: the figure is enlarged {S:.2f} times, draw it larger or use a smaller --scale')
    src = np.float32([W / 2, H / 2]); dst = (M @ np.array([src[0], src[1], 1])) * a.scale
    T = np.array([[S, 0, dst[0] - S * src[0]], [0, S, dst[1] - S * src[1]], [0, 0, 1.]])
    OW, OH = round(old.shape[1] * a.scale), round(old.shape[0] * a.scale)

def warp(i, M):  # one resize only, premultiplied, blurred first when it shrinks
    k = float(np.hypot(M[0, 0], M[1, 0]))
    if k < .9: i = cv2.GaussianBlur(i, (0, 0), .32 / k)
    return np.clip(cv2.warpAffine(i, np.float32(M[:2]), (OW, OH), flags=cv2.INTER_CUBIC if k < 1.5 else cv2.INTER_LINEAR, borderValue=0), 0, 1)

eh, ew = cov.shape; k = a.width / ew
E = T @ np.array([[k, 0, a.at[0] - k * ew / 2], [0, k, a.at[1] - k * eh / 2], [0, 0, 1.]])
F = warp(pre(f), T); P = np.dstack([col * cov[..., None], cov]) * a.opacity
front = warp(P * fr[..., None], E); back = warp(P * (1 - fr)[..., None], E)
def over(t, b): return t + b * (1 - t[..., 3:])
R = over(front, over(F, back)); A = R[..., 3]; A[A < .012] = 0
C = np.clip(R[..., :3] / np.maximum(A, 1e-3)[..., None], 0, 1)
if (A > .3).any():  # edge colour under the see-through part, so the engine's filtering shows no rim
    j = distance_transform_edt(A <= .3, return_distances=False, return_indices=True); C = np.where((A < .03)[..., None], C[j[0], j[1]], C)
cut = [n for n, v in (('left', A[:, 0]), ('right', A[:, -1]), ('top', A[0]), ('bottom', A[-1])) if (v > .1).any()]
cv2.imwrite(a.out, (np.dstack([C, A]) * 255 + .5).astype(np.uint8))
ys, xs = np.where(A > .08); print(f'{a.out} {OW}x{OH}, picture x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}, touches the canvas edge: {", ".join(cut) or "no"}')
