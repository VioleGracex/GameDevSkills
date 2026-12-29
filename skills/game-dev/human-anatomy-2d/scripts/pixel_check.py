"""pixel_check.py - measures pixel art stills and clips. It finds suspects; the eye decides.
  python pixel_check.py still <png | folder> [--colors 32]
  python pixel_check.py anim  <folder | gif/webp | sheet.png --cols N [--rows M]> [--loop] [--hop] [--colors 32] [--out sheet.png]
  python pixel_check.py selftest
Exit code 1 = faults. Needs Pillow and numpy."""
import argparse, glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageSequence

def rgba(im): return np.asarray(im.convert('RGBA')).copy()
def solid(a): return a[..., 3] > 127
def code(a): return (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]

def grid(a):
    """(n, share): the coarsest grid most colour edges fall on. share 1 = every edge"""
    q = np.where(solid(a), code(a), -1); best = (1, 1.)
    for n in range(8, 1, -1):
        shares = []
        for ax in (0, 1):
            e = (np.diff(q, axis=ax) != 0).sum(1-ax); k = np.arange(1, len(e)+1) % n
            if e.sum() < 60: return 1, 1.
            shares.append(max(e[k == i].sum() for i in range(n))/e.sum())
        s = min(shares)
        if s > .995: return n, 1.
        if s > (.82 if n == 2 else .62) and best[0] == 1: best = (n, s)
    return best

def still(a, colors):
    f, m = [], solid(a); al = a[..., 3]; soft = int(((al > 0) & (al < 255)).sum())
    if not m.any(): return ['EMPTY']
    if soft: f.append(f'SOFT PIXELS {soft}')
    c = code(a)[m]; k = len(np.unique(c))
    if k > colors: f.append(f'TOO MANY COLOURS {k} (limit {colors})')
    if (c == 0).sum() > 3: f.append(f'PURE BLACK {(c == 0).sum()} pixels')
    n, s = grid(a)
    if n > 1: f.append(f'UPSCALED {n}x: save it at 1x' if s == 1 else f'MIXELS: {s:.0%} of the edges sit on a {n}-pixel grid, the rest do not')
    p = np.pad(m, 1); nb = sum(np.roll(p, (i, j), (0, 1))[1:-1, 1:-1].astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
    lone = int((m & (nb == 0)).sum())
    if lone: f.append(f'STRAY PIXELS {lone}')
    return f

def read(path, cols=None, rows=1):
    if os.path.isdir(path):
        fs = sorted(p for p in glob.glob(os.path.join(path, '*')) if p.lower().endswith(('.png', '.webp')))
        if not fs: sys.exit(f'no pictures in {path}')
        return [rgba(Image.open(p)) for p in fs]
    im = Image.open(path)
    if getattr(im, 'is_animated', False): return [rgba(f) for f in ImageSequence.Iterator(im)]
    if not cols: return [rgba(im)]
    a = rgba(im); h, w = a.shape[0]//rows, a.shape[1]//cols
    fr = [a[j*h:(j+1)*h, i*w:(i+1)*w] for j in range(rows) for i in range(cols)]; return [f for f in fr if solid(f).any()]

def same_canvas(fr):
    H, W = max(f.shape[0] for f in fr), max(f.shape[1] for f in fr); W += W % 2; o = []
    for f in fr:
        h, w = f.shape[:2]; b = np.zeros((H, W, 4), np.uint8); x = (W-w)//2; b[H-h:, x:x+w] = f; o.append(b)
    return o

def shift(a, b, reach):
    """how far the picture b has to be moved sideways to lie on a"""
    ma, mb = solid(a), solid(b); A, B = a[..., :3].astype(float), b[..., :3].astype(float); best = (1e9, 0)
    for d in range(-reach, reach+1):
        m2 = np.roll(mb, d, 1); both, one = ma & m2, ma ^ m2
        e = np.abs(A-np.roll(B, d, 1)).sum(2)[both].sum()+255*one.sum()
        best = min(best, (e+abs(d)*20, d))
    return best[1]

def anim(fr, loop=False, hop=False, colors=32):
    f, sizes = [], {x.shape[:2] for x in fr}; n = len(fr)
    if len(sizes) > 1: f.append(('note', f'frames have {len(sizes)} sizes: placed bottom centre, as a game would'))
    fr = same_canvas(fr); H, W = fr[0].shape[:2]
    for i, a in enumerate(fr):
        for s in still(a, colors): f.append(('fault', f'frame {i}: {s}'))
    if n < 2: return f, fr
    m = [solid(a) for a in fr]
    if any(not x.any() for x in m): return f, fr
    low = [np.where(x.any(1))[0].max() for x in m]; top = min(np.where(x.any(1))[0].min() for x in m); tall = max(low)-top+1
    if not hop and max(low)-min(low) > max(1, tall*.02): f.append(('fault', f'FOOT LINE MOVES {max(low)-min(low)} px, lowest rows {[int(v) for v in low]}'))
    area = np.array([x.sum() for x in m], float); p = (area.max()-area.min())/np.median(area)
    if p > .18: f.append(('fault', f'SIZE PULSES {p:.0%} (largest frame {int(area.argmax())}, smallest {int(area.argmin())})'))
    # the head: the solid mass in the upper part, found per frame, compared by its picture and not by its box
    pairs = [(i, (i+1) % n) for i in range(n if loop else n-1)]; cut = top+int(tall*.5); reach = max(3, W//5)
    d = [shift(fr[i][:cut], fr[j][:cut], reach) for i, j in pairs]; lim = max(2, round(tall*.035)); big = [k for k, v in enumerate(d) if abs(v) >= lim]
    if big: f.append(('fault', 'HEAD SNAPS sideways: '+', '.join(f'{pairs[k][0]}>{pairs[k][1]} {-d[k]:+d} px' for k in big)))
    for i, j in pairs:
        e = np.abs(fr[i].astype(int)-fr[j]).sum(); g = np.abs(fr[i].astype(int)-fr[j][:, ::-1]).sum()
        if g < e*.35 and e > 0 and (m[i] ^ m[j]).mean() > .02: f.append(('note', f'MIRRORED: frame {j} is frame {i} turned round. Fine for front and back walks, wrong for a side view'))
    diff = [np.abs(fr[i].astype(int)-fr[j]).any(2).sum()/max(area[i], 1) for i, j in pairs]
    for (i, j), v in zip(pairs, diff):
        if v == 0: f.append(('note', f'SAME PICTURE: frames {i} and {j}'))
    if loop and n > 3 and diff[-1] > 1.8*np.median(diff[:-1])+.05: f.append(('fault', f'LOOP SEAM: last to first changes {diff[-1]:.0%}, a usual step {np.median(diff[:-1]):.0%}'))
    sets = [np.unique(code(a)[x], return_counts=True) for a, x in zip(fr, m)]; every = {}
    for c, k in sets:
        for q, z in zip(c, k): every.setdefault(int(q), []).append(int(z))
    odd = [q for q, z in every.items() if len(z) < n and max(z) > .03*np.median(area)]
    if odd: f.append(('fault', 'COLOURS FLICKER: '+', '.join('#%06x' % q for q in odd[:6])+' fill an area in some frames and are missing in others'))
    return f, fr

def sheet(fr, out, z=None):
    H, W = fr[0].shape[:2]; z = z or max(1, min(6, 260//max(H, W))); cols = min(8, len(fr)); rows = -(-len(fr)//cols); g = 14
    s = Image.new('RGB', (cols*(W*z+8)+8, rows*(H*z+g+8)+8), (122, 150, 92)); dr = ImageDraw.Draw(s)
    for i, a in enumerate(fr):
        x, y = 8+i%cols*(W*z+8), 8+i//cols*(H*z+g+8); dr.text((x, y), str(i), fill=(255, 255, 255)); dr.line((x+W*z//2, y+g, x+W*z//2, y+g+H*z), fill=(200, 60, 60)); im = Image.fromarray(a).resize((W*z, H*z), 0); s.paste(im, (x, y+g), im); dr.line((x, y+g+H*z, x+W*z, y+g+H*z), fill=(60, 60, 90))
    s.save(out)

def selftest():
    def fig(head=0, tail=0, foot=0, tone=(90, 60, 40), w=40, h=44):
        a = np.zeros((h, w, 4), np.uint8); r = np.random.default_rng(3)
        for (y0, y1, x0, x1), c in (((4, 20, 13+head, 27+head), (200, 150, 110)), ((20, 34, 15, 25), tone), ((34, h-foot, 16, 19), (50, 40, 60)), ((34, h-foot, 21, 24), (50, 40, 60))): a[y0:y1, x0:x1, :3] = c; a[y0:y1, x0:x1, 3] = 255
        a[10:12, 17+head:19+head, :3] = (40, 20, 20); a[10:12, 22+head:24+head, :3] = (40, 20, 20)
        if tail: a[24:27, 25:25+tail] = (*tone, 255)
        return a
    def has(fr, word, **k): return any(word in t for kind, t in anim(fr, **k)[0] if kind == 'fault')
    trim = lambda a: a[:, np.where(solid(a).any(0))[0].min():np.where(solid(a).any(0))[0].max()+1]
    good = [fig(), fig(1), fig(), fig(1)]; big = np.kron(fig(), np.ones((3, 3, 1), np.uint8)); r = np.random.default_rng(1)
    noise = np.dstack([r.integers(30, 220, (30, 30, 3)).astype(np.uint8), np.full((30, 30), 255, np.uint8)]); mixed = np.kron(noise, np.ones((3, 3, 1), np.uint8)); mixed[40:70, 40:70, :3] = r.integers(30, 220, (30, 30, 3)); soft = fig(); soft[5, 14, 3] = 90; dot = fig(); dot[1, 1] = (9, 9, 9, 255)
    tests = {'good clip is clean': not [x for x in anim(good, True)[0] if x[0] == 'fault'], 'jumping head': has([fig(-4), fig(4), fig(-4), fig(4)], 'HEAD SNAPS'), 'tail moves the box': has([trim(fig()), trim(fig(tail=12)), trim(fig()), trim(fig(tail=12))], 'HEAD SNAPS'), 'same clip on one canvas': not has([fig(), fig(tail=12), fig(), fig(tail=12)], 'HEAD SNAPS'), 'foot line': has([fig(), fig(foot=4)], 'FOOT LINE'), 'hop allowed': not has([fig(), fig(foot=4)], 'FOOT LINE', hop=True), 'palette': has([fig(), fig(tone=(20, 90, 200))], 'COLOURS FLICKER'), 'upscaled': any('UPSCALED 3x' in s for s in still(big, 32)), 'mixels': any('MIXELS' in s for s in still(mixed, 99999)), '1x noise is not mixels': not any('MIXELS' in s or 'UPSCALED' in s for s in still(noise, 99999)), 'soft': any('SOFT' in s for s in still(soft, 32)), 'stray': any('STRAY' in s for s in still(dot, 32))}
    for k, v in tests.items(): print('ok  ' if v else 'FAIL', k)
    return all(tests.values())

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('mode', choices=['still', 'anim', 'selftest']); p.add_argument('path', nargs='?'); p.add_argument('--colors', type=int, default=32); p.add_argument('--cols', type=int); p.add_argument('--rows', type=int, default=1); p.add_argument('--loop', action='store_true'); p.add_argument('--hop', action='store_true'); p.add_argument('--out'); a = p.parse_args()
    if a.mode == 'selftest': ok = selftest(); print('SELFTEST', 'PASSED' if ok else 'FAILED'); sys.exit(not ok)
    if not a.path or not os.path.exists(a.path): sys.exit('path not found')
    if a.mode == 'still':
        fs = sorted(glob.glob(os.path.join(a.path, '*.png'))) if os.path.isdir(a.path) else [a.path]; bad = 0
        for q in fs:
            r = still(rgba(Image.open(q)), a.colors); bad += bool(r)
            if r: print(os.path.basename(q)+': '+'; '.join(r))
        print(f'{len(fs)} pictures, {bad} with faults'); sys.exit(bool(bad))
    r, fr = anim(read(a.path, a.cols, a.rows), a.loop, a.hop, a.colors)
    for kind, t in r: print(f'{kind}: {t}')
    n = sum(k == 'fault' for k, _ in r); print(f'{len(fr)} frames, {n} faults')
    if a.out: sheet(fr, a.out)
    sys.exit(bool(n))
