"""Checks a side-view walk or run cycle with every limb in its own colour.
  gait_check.py joints cycle.json [--frames DIR] --out sheet.png     from a rig that can write its joints (exact)
  gait_check.py colors DIR --gait walk --ground 72 [--stride 43] --out sheet.png   from pictures painted in the key colours (drawn art)
  gait_check.py selftest
Figure faces right (use --flip for left), frames are one full cycle in place, y grows downward. Exit code 1 = faults found."""
import argparse, glob, json, os, sys, warnings
import numpy as np
from PIL import Image, ImageDraw
warnings.filterwarnings('ignore', category=RuntimeWarning)      # hidden limbs are empty on purpose
KEY = {'near': dict(up=(30, 60, 160), lo=(60, 120, 230), hand=(150, 205, 255), thigh=(20, 110, 50), shin=(60, 190, 80), boot=(170, 240, 130)),
       'far': dict(up=(140, 20, 30), lo=(225, 50, 50), hand=(255, 150, 170), thigh=(170, 80, 0), shin=(245, 140, 20), boot=(255, 205, 90))}
BODY = (236, 236, 236)
PT = ('shoulder', 'elbow', 'hand', 'hip', 'knee', 'ankle', 'heel', 'toe')
LIM = {'walk': dict(duty=(.53, .68), contact=(0, 32), stance=(10, 38), swing=(45, 95), bob=(.012, .07), low=(-.04, .16), elbow=(5, 55), ahead=1.05),
       'run': dict(duty=(.2, .45), contact=(8, 45), stance=(28, 65), swing=(75, 135), bob=(.03, .12), low=(.08, .26), elbow=(60, 125), ahead=.85)}

def load(f): d = json.load(open(f, encoding='utf-8')); return d
def arr(d, side, k): return np.array([[np.nan]*2 if fr[side].get(k) is None else fr[side][k] for fr in d['frames']], float)
def bend(a, b, c):
    """0 = straight; and the side the joint points to (+ forward)"""
    u, v = b-a, c-b; cr = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]; return np.degrees(np.arctan2(np.abs(cr), (u*v).sum(1))), np.sign(cr)
def check(d, soft=1.):
    """-> faults [(code, words, frames)], notes, numbers"""
    n = len(d['frames']); g = d['gait']; L = LIM[g]; H = d['height']; px = H/59*soft; G = d['ground']; F, N, num = [], [], {}
    P = {s: {k: arr(d, s, k) for k in PT} for s in ('near', 'far')}; half = n//2; hipy = np.nanmean([P[s]['hip'][:, 1] for s in P], 0)
    fr = lambda m: [int(i)+1 for i in np.where(m)[0]]; duty = []; land = {}; knee = {}; stance = {}
    for s in P:
        q = P[s]; hy, ty = G-q['heel'][:, 1], G-q['toe'][:, 1]; tol = max(.7*H/59, .7); on = {'heel': hy < tol, 'toe': ty < tol}; down = on['heel'] | on['toe']; gone = np.isnan(hy) & np.isnan(ty)
        for i in np.where(gone)[0]: down[i] = down[i-1]                    # hidden behind the near leg: as in the frame before
        stance[s] = down; duty.append(down.mean())
        low = np.fmin(hy, ty); 
        if (low < -1.*px).any(): F.append(('SINKS', f'{s} foot goes {-np.nanmin(low):.1f} px under the ground', fr(low < -1.*px)))
        st = np.where(down & ~np.roll(down, 1))[0]
        if len(st) != 1: F.append(('FOOTFALL', f'{s} foot lands {len(st)} times in one cycle, wanted 1', fr(down))); land[s] = int(st[0]) if len(st) else 0
        else: land[s] = int(st[0])
        steps = [(i, q[k][(i+1) % n, 0]-q[k][i, 0]) for k in on for i in range(n) if on[k][i] and on[k][(i+1) % n]]; steps = [t for t in steps if np.isfinite(t[1])]
        if steps:
            v = np.array([t[1] for t in steps]); want = -d['stride']/n if d.get('stride') else np.median(v); num[f'{s} slide px/frame'] = round(float(np.abs(v-want).max()), 2); num['stride for the game'] = round(float(-np.median(v)*n), 1)
            bad = sorted({t[0]+1 for t in steps if abs(t[1]-want) > .45*px})
            if bad: F.append(('SLIDES', f'{s} foot slips up to {np.abs(v-want).max():.1f} px per frame against the ground', bad))
        b, side = bend(q['hip'], q['knee'], q['ankle']); knee[s] = b; m = (b > 12*soft) & (side < 0)
        if m.any(): F.append(('KNEE WRONG WAY', f'{s} knee points backward', fr(m)))
        eb, side = bend(q['shoulder'], q['elbow'], q['hand']); m = (eb > 14*soft) & (side > 0)
        if m.any(): F.append(('ELBOW WRONG WAY', f'{s} elbow points forward', fr(m)))
        if np.isfinite(eb).any() and not L['elbow'][0] <= np.nanmean(eb) <= L['elbow'][1]: N.append(('ELBOW', f'{s} elbow bends {np.nanmean(eb):.0f} degrees on average, usual for a {g} {L["elbow"]}'))
        num[f'{s} elbow'] = f'{np.nanmin(eb):.0f}..{np.nanmax(eb):.0f}' if np.isfinite(eb).any() else 'hidden'
        l1, l2 = np.nanmax(np.hypot(*(q['knee']-q['hip']).T)), np.nanmax(np.hypot(*(q['ankle']-q['knee']).T)); r = np.hypot(*(q['ankle']-q['hip']).T)/(l1+l2); num[f'{s} leg reach'] = round(float(np.nanmax(r)), 3)
        if soft == 1 and np.nanmax(r) > .9985: F.append(('LEG TOO SHORT', f'{s} leg is stretched straight and the foot cannot reach its place', fr(r > .9985)))
        for a, c, w in (('hip', 'knee', 'thigh'), ('knee', 'ankle', 'shin'), ('shoulder', 'elbow', 'upper arm'), ('elbow', 'hand', 'lower arm')):
            t = np.hypot(*(q[a]-q[c]).T); m = np.abs(t/np.nanmedian(t)-1) > .12*soft
            if soft == 1 and m.any(): F.append(('STRETCHES', f'{s} {w} changes length by {np.nanmax(np.abs(t/np.nanmedian(t)-1))*100:.0f}%', fr(m)))
        c = land[s]; ph = lambda a, z: np.nanmax([b[(c+i) % n] for i in range(round(a*n), max(round(z*n), round(a*n)+1))]); du = down.mean(); at = dict(contact=b[c], stance=ph(.04, du*.72), swing=ph(du, 1.)); num[f'{s} knee landing/stance/swing'] = '/'.join(f'{v:.0f}' for v in at.values())
        for k, v in at.items():
            if np.isfinite(v) and not L[k][0]-3 <= v <= L[k][1]+3: N.append(('STIFF KNEE' if v < L[k][0] else 'KNEE TOO BENT', f'{s} knee {v:.0f} degrees at {k}, usual for a {g} {L[k]}'))
        leg = l1+l2; ahead = (q['ankle'][c, 0]-q['hip'][c, 0])/leg; num[f'{s} lands ahead'] = f'{ahead:.2f} leg'
        if ahead > L['ahead']: N.append(('LANDS TOO FAR', f'{s} foot lands {ahead:.2f} leg lengths ahead of the hip (over {L["ahead"]})'))
        hd, ft = q['hand'][:, 0]-q['shoulder'][:, 0], q['ankle'][:, 0]-q['hip'][:, 0]; m = np.isfinite(hd) & np.isfinite(ft)
        if m.sum() > n*.5:
            co = float(np.corrcoef(hd[m], ft[m])[0, 1]) if np.ptp(hd[m]) > 1*px else 0.; num[f'{s} arm against leg'] = round(co, 2)
            if np.ptp(hd[m]) <= 2.5*px: F.append(('STIFF ARM', f'{s} hand moves only {np.ptp(hd[m]):.1f} px', []))
            elif co > -.6: F.append(('SAME SIDE', f'{s} arm swings with the {s} leg (match {co:+.2f}, wanted under -0.6)', []))
    num['on the ground'] = f'{np.mean(duty)*100:.0f}% of the cycle'; both, none = stance['near'] & stance['far'], ~stance['near'] & ~stance['far']; num['both down / both up'] = f'{both.sum()} / {none.sum()} of {n} frames'
    if g == 'walk' and none.any(): F.append(('FLOATS', 'a walk always has a foot on the ground', fr(none)))
    if g == 'run' and none.sum() < 2: F.append(('NO FLIGHT', 'a run has both feet in the air twice per cycle', []))
    if g == 'run' and both.any(): F.append(('BOTH DOWN', 'in a run the feet are never down together', fr(both)))
    if not L['duty'][0] <= np.mean(duty) <= L['duty'][1]: N.append(('TIMING', f'each foot is down {np.mean(duty)*100:.0f}% of the cycle, usual for a {g} {L["duty"][0]*100:.0f}-{L["duty"][1]*100:.0f}%'))
    gap = (land['far']-land['near']) % n
    if abs(gap-n/2) > 1*max(1, soft-.5): F.append(('LIMPS', f'the feet land {gap} and {n-gap} frames apart', [land['near']+1, land['far']+1]))
    for k in ('ankle', 'hand'):
        a, b = (P[s][k]-P[s]['hip' if k == 'ankle' else 'shoulder'] for s in ('near', 'far')); e = np.hypot(*(a-np.roll(b, half, 0)).T); lim = (2.5 if soft == 1 else 3.5)*px
        if n % 2 == 0 and np.isfinite(e).any() and np.nanmax(e) > lim: F.append(('LIMPS', f'near and far {k} do not make the same move ({np.nanmax(e):.1f} px apart half a cycle later)', fr(e > lim)))
    up = G-hipy; up = np.roll(up, -land['near']); amp = np.ptp(up); num['body bob'] = f'{amp:.1f} px = {amp/H*100:.1f}% of the height'
    if not L['bob'][0] <= amp/H <= L['bob'][1]: N.append(('BOB', f'the body moves {amp/H*100:.1f}% of its height, usual for a {g} {L["bob"][0]*100:.0f}-{L["bob"][1]*100:.0f}%'))
    if amp > .6*px:
        t = np.arange(n)/n; z = (up*np.exp(-4j*np.pi*t)).sum(); lo = ((np.angle(-z)*-1/(4*np.pi)) % .5); lo = lo-.5 if lo > .4 else lo; num['lowest at'] = f'{lo*100:.0f}% after landing'
        if not L['low'][0] <= lo <= L['low'][1]: F.append(('BOB TIMING', f'the body is lowest {lo*100:.0f}% after landing, wanted {L["low"][0]*100:.0f} to {L["low"][1]*100:.0f}%', []))
        if n % 2 == 0 and np.abs(up-np.roll(up, half)).max() > max(1.01, .35*amp)*soft: F.append(('LIMPS', 'the two steps do not bounce alike', []))
    cr = []
    for s, o in (('near', 'far'), ('far', 'near')):                      # where the legs cross while one carries the weight: under the body (Younis, 14:44)
        x = P['near']['ankle'][:, 0]-P['far']['ankle'][:, 0]; mid = (P['near']['ankle'][:, 0]+P['far']['ankle'][:, 0])/2-(P['near']['hip'][:, 0]+P['far']['hip'][:, 0])/2; i = np.where(np.sign(x) != np.sign(np.roll(x, -1)))[0]
        cr = [np.nanmean([mid[j], mid[(j+1) % n]]) for j in i]
    if cr:
        w = max(cr, key=abs); num['legs cross at'] = ', '.join(f'{c:+.1f} px' for c in cr)
        if abs(w) > .28*H*.45*soft: F.append(('OFF BALANCE', f'the legs cross {w:+.1f} px from under the hip', []))
    X = np.concatenate([np.concatenate([P[s][k]-P['near']['hip'] for k in ('elbow', 'hand', 'knee', 'ankle')], 1) for s in P], 1); mv = np.nanmean(np.abs(np.roll(X, -1, 0)-X), 1); num['move per frame'] = f'{mv.min():.1f}..{mv.max():.1f} px'; md = np.median(mv)
    if mv.max() > 2.2*md: F.append(('JUMPS', f'frame {mv.argmax()+1} to {(mv.argmax()+1) % n+1} moves {mv.max()/md:.1f} times as much as the others', [int(mv.argmax())+1]))
    if mv.min() < .2*md: F.append(('STUTTERS', f'frame {mv.argmin()+1} hardly differs from the next', [int(mv.argmin())+1]))
    return F, N, num, land
def names(d, land):
    """the phase of every frame"""
    n = len(d['frames']); out = ['']*n; H = [np.nanmean([f[s]['hip'][1] for s in ('near', 'far') if f[s].get('hip')] or [0]) for f in d['frames']]; h = n//2
    for s in ('near', 'far'):
        c = land[s]; w = [(c+i) % n for i in range(h)]; lo = max(w, key=lambda i: H[i]); hi = min(w, key=lambda i: H[i]); out[lo], out[hi] = 'DOWN', 'FLIGHT' if d['gait'] == 'run' else 'UP'; out[c] = 'CONTACT '+s
    return out
def sheet(d, res, out, frames=None, cols=8):
    """coloured frames with joints, then the paths of hands and feet, then the findings"""
    F, N, num, land = res; n = len(d['frames']); H = d['height']; G = d['ground']; z = max(2, round(230/H)); xs = [p[0] for f in d['frames'] for s in ('near', 'far') for p in f[s].values() if p]; cx = (min(xs)+max(xs))/2; w = int((max(xs)-min(xs)+26)*z); top = G-H*1.12; h = int((G+6-top)*z)+18; rows = -(-n//cols); W = w*cols
    im = Image.new('RGB', (W, h*(rows+1)+20*max(len(num)//3+1, len(F)+len(N)+1)+30), (38, 42, 54)); D = ImageDraw.Draw(im); nm = names(d, land); to = lambda p, ox, oy: ((p[0]-cx)*z+ox+w/2, (p[1]-top)*z+oy+18); bad = {i for f in F for i in f[2]}
    def bones(f, ox, oy, k=1.):
        for s in ('far', 'near'):
            for a, b, c in (('shoulder', 'elbow', 'up'), ('elbow', 'hand', 'lo'), ('hip', 'knee', 'thigh'), ('knee', 'ankle', 'shin'), ('heel', 'toe', 'boot')):
                if f[s].get(a) and f[s].get(b): D.line([to(f[s][a], ox, oy), to(f[s][b], ox, oy)], fill=(20, 20, 26) if frames else KEY[s][c], width=2 if frames else 3*z)
            for a in PT[:6]:
                if f[s].get(a): x, y = to(f[s][a], ox, oy); D.ellipse([x-3, y-3, x+3, y+3], fill=(255, 255, 255), outline=(0, 0, 0))
    for i, f in enumerate(d['frames']):
        ox, oy = i % cols*w, i//cols*h; D.line([(ox, to((0, G), ox, oy)[1]), (ox+w, to((0, G), ox, oy)[1])], fill=(120, 128, 150))
        if frames: q = frames[i]; q = q.resize((q.width*z, q.height*z), 0); a = to((0, 0), ox, oy); c = q.crop((int(ox-a[0]), int(max(0, oy+18-a[1])), int(ox-a[0]+w), q.height)); im.paste(c, (ox, int(max(oy+18, a[1]))), c)
        bones(f, ox, oy); D.text((ox+4, oy+3), f'{i+1} {nm[i]}', fill=(255, 110, 110) if i+1 in bad else (230, 232, 240))
    oy = rows*h
    for j, (t, ks) in enumerate((('feet: flat on the line, one smooth loop', ('heel', 'toe')), ('ankles and knees', ('ankle', 'knee')), ('hands and elbows: soft arcs', ('hand', 'elbow')), ('hips and shoulders: small and even', ('hip', 'shoulder')))):
        ox = j*2*w; D.text((ox+4, oy+3), t, fill=(230, 232, 240)); y = to((0, G), ox, oy)[1]; D.line([(ox+w/2, y), (ox+w*1.5, y)], fill=(120, 128, 150))
        for s in ('far', 'near'):
            for k, c in zip(ks, ('boot', 'shin') if 'heel' in ks or 'ankle' in ks else ('hand', 'lo')):
                q = [to(f[s][k], ox+w/2, oy) for f in d['frames'] if f[s].get(k)]
                if len(q) > 1: D.line(q+q[:1], fill=KEY[s][c], width=1); [D.ellipse([x-2, y-2, x+2, y+2], fill=KEY[s][c]) for x, y in q]
    y = (rows+1)*h+8
    for i, (c, t, f) in enumerate([(a, b, c) for a, b, c in F]+[(a, 'note: '+b, []) for a, b in N] or [('CLEAN', 'no faults found', [])]): D.text((8, y+20*i), f'{c}: {t}'+(f'   frames {f}' if f else ''), fill=(255, 110, 110) if i < len(F) else (255, 214, 120) if i < len(F)+len(N) else (140, 230, 140))
    for i, (k, v) in enumerate(num.items()): D.text((W//2+8+(i % 3)*(W//6), y+20*(i//3)), f'{k}: {v}', fill=(190, 196, 214))
    im.save(out)
def say(res):
    F, N, num, _ = res; [print(f'FAULT {c}: {t}', f'frames {f}' if f else '') for c, t, f in F]; [print(f'note  {c}: {t}') for c, t in N]; print('; '.join(f'{k}: {v}' for k, v in num.items())); print(f'{len(F)} faults, {len(N)} notes')
def grow(m, k):
    for _ in range(k): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def from_colors(ims, gait, ground, stride=None):
    """joints out of pictures painted in the key colours. A joint is where two colours of one limb meet. Hidden parts stay empty"""
    fr = []; hs = []
    for im in ims:
        a = np.asarray(im.convert('RGBA')).astype(int); ys = np.where(a[..., 3].any(1))[0]; hs.append(ys[-1]-ys[0]+1); o = {}
        for s in KEY:
            m = {k: (np.abs(a[..., :3]-c).sum(2) < 30) & (a[..., 3] > 128) for k, c in KEY[s].items()}; q = o[s] = {}
            def ends(k, j):                                                 # the end of a part that is farthest from its joint
                y, x = np.where(m[k]); e = np.hypot(x-j[0], y-j[1]); t = e >= np.percentile(e, 88); return [float(x[t].mean()+.5), float(y[t].mean()+.5)]
            def meet(k, l):
                if m[k].sum() < 4 or m[l].sum() < 4: return None
                p = np.pad(m[l], 2); g = np.zeros_like(p)
                for dy in range(-2, 3):
                    for dx in range(-2, 3): g |= np.roll(p, (dy, dx), (0, 1))
                y, x = np.where(m[k] & g[2:-2, 2:-2]); return [float(x.mean()+.5), float(y.mean()+.5)] if len(y) else None
            seen = {k: v.copy() for k, v in m.items()}
            if s == 'far':                                                  # a far part that the near limbs partly cover cannot be measured
                nb = np.zeros(a.shape[:2], bool); r_ = max(1, round(hs[-1]/59))
                for c in KEY['near'].values(): nb |= np.abs(a[..., :3]-c).sum(2) < 30
                for ks in (('up', 'lo'), ('lo', 'hand'), ('thigh', 'shin'), ('shin', 'boot'), ('boot',)):
                    u = np.logical_and.reduce([grow(m[k], 2+r_) for k in ks]) if len(ks) > 1 else grow(m['boot'], 1+r_)
                    if (u & nb).any():
                        if ks == ('boot',): seen['boot'][:] = False
                        elif ks == ('lo', 'hand'): seen['hand'][:] = False
                        else: seen[ks[0]+'>'] = 0
            hid = lambda k: k+'>' in seen
            q['elbow'], q['knee'], q['ankle'] = None if hid('up') else meet('up', 'lo'), None if hid('thigh') else meet('thigh', 'shin'), None if hid('shin') or not seen['boot'].any() else meet('shin', 'boot')
            if q['elbow']: q['shoulder'] = ends('up', q['elbow'])
            if q['knee']: q['hip'] = ends('thigh', q['knee'])
            if seen['hand'].sum() > 3: y, x = np.where(m['hand']); q['hand'] = [float(x.mean()+.5), float(y.mean()+.5)]
            if seen['boot'].sum() > 5: y, x = np.where(m['boot']); l, r = x <= x.min()+2, x >= x.max()-2; q['heel'], q['toe'] = [float(x.min()), float(y[l].max()+1)], [float(x.max()+1), float(y[r].max()+1)]
        fr.append(o)
    return dict(gait=gait, ground=ground, stride=stride, height=float(np.median(hs)), frames=fr)
# ---- self test: a clean walk and run, and the same with one thing broken each
def model(gait, n=16, br=None, z=1.):
    w = gait == 'walk'; s, hf, lift, bob, arm, mid, el, eb = (.6, 10., 3.6, .9, 30, 3, 10, 24) if w else (.36, 9., 7., 1.6, 45, -6, 68, 28); G = 72.; stride = 2*hf/s; fr = []; l = 13.2 if w else 13.4
    def foot(p):
        p %= 1; hl, to, ak = np.array([-3., 4.]), np.array([5., 4.]), 4.; rot = lambda t: np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
        def gr(q): t = np.radians(-14*(1-q/.16) if q < .16 else 42*((q-.58)/.42)**1.5 if q > .58 else 0); pv = hl if t < 0 else to; return np.array([hf*(1-2*q), -ak])+pv-rot(t)@pv, t
        if p < s: a, t = gr(p/s)
        else: q = (p-s)/(1-s); a0, t0 = gr(1.); a1, t1 = gr(0.); e = .75*q*q*(3-2*q)+.25*q; a = a0*(1-e)+a1*e-np.array([0, lift*np.sin(np.pi*q**.8)]); t = (t0+(np.radians(52 if w else 80)-t0)*np.sin(np.pi*min(q/.7, 1)))*(1-q)**.8+t1*q*q
        return a, t, rot(t)@hl, rot(t)@to
    for i in range(n):
        p = i/n; lo = (.05 if w else .17)+(.25 if br == 'bob' else 0); hip = np.array([38., G-(29.2 if w else 29.4)+bob*np.cos(4*np.pi*(p-lo))]); o = {}
        for sd, f in (('near', 0.), ('far', .5)):
            q = p+f+(.12 if br == 'limp' and sd == 'far' else 0); a, t, h, to = foot(q); a = a+[38, G]
            if br == 'sink' and q % 1 < .3: a[1] += 3
            if br == 'float' and .2 < q % 1 < s: a[1] -= 3
            if br == 'behind': a[0] -= 9
            if br == 'jump' and i == 9: a[0] += 14; 
            hh = hip+0; v = a-hh; r = np.hypot(*v); k = min(r, 2*l-.05); u = v/r; e = np.sqrt(l*l-k*k/4); e = -e if br == 'knee' else e; kn = hh+u*k/2+np.array([u[1], -u[0]])*e
            c = np.cos(2*np.pi*(p+f)-.12)*(-1 if br == 'arms' else 1)*(0 if br == 'stiff' else 1); th = np.radians(mid-arm*c); b = np.radians(el+eb*(1-c)/2)*(-1 if br == 'elbow' else 1); sh = hip+[1+2*f, -17]; dr = lambda t: np.array([np.sin(t), np.cos(t)]); eo = sh+dr(th)*7; ha = eo+dr(th+b)*7
            o[sd] = {k: [float(x) for x in np.array(x)*z] for k, x in zip(PT, (sh, eo, ha, hh, kn, a, a+h, a+to))}
        fr.append(o)
    return dict(gait=gait, ground=G*z, stride=stride*(1.4 if br == 'slide' else 1)*z, height=59.*z, frames=fr)
def paint(d, z=1):
    out = []
    for f in d['frames']:
        im = Image.new('RGBA', (int(80*z), int(80*z))); D = ImageDraw.Draw(im)
        for s in ('far', 'near'):
            for a, b, c, w in (('hip', 'knee', 'thigh', 6), ('knee', 'ankle', 'shin', 5), ('shoulder', 'elbow', 'up', 5), ('elbow', 'hand', 'lo', 4), ('heel', 'toe', 'boot', 3)):
                p, q = f[s][a], f[s][b]; r = w*z/2
                if c == 'boot': k = f[s]['ankle']; D.polygon([tuple(p), tuple(q), tuple(k)], fill=KEY[s][c]+(255,)); continue
                D.line([tuple(p), tuple(q)], fill=KEY[s][c]+(255,), width=int(w*z)); [D.ellipse([x-r, y-r, x+r, y+r], fill=KEY[s][c]+(255,)) for x, y in (p, q)]
            x, y = f[s]['hand']; r = 2.5*z; D.ellipse([x-r, y-r, x+r, y+r], fill=KEY[s]['hand']+(255,))
        out.append(im)
    return out
WANT = {'slide': 'SLIDES', 'sink': 'SINKS', 'arms': 'SAME SIDE', 'stiff': 'STIFF ARM', 'elbow': 'ELBOW WRONG WAY', 'knee': 'KNEE WRONG WAY', 'limp': 'LIMPS', 'behind': 'OFF BALANCE', 'jump': 'JUMPS', 'bob': 'BOB TIMING', 'float': 'FLOATS'}
def selftest():
    ok = True
    for g in ('walk', 'run'):
        for n in (8, 12, 16):
            F, N, num, _ = check(model(g, n)); ok &= not F and not N; print('ok  ' if not F and not N else 'FAIL', g, n, 'clean:', F or 'no faults', N or '')
        for b, w in WANT.items():
            if b == 'float' and g == 'run': continue
            F = check(model(g, 16, b))[0]; c = {f[0] for f in F}; hit = w in c or b == 'jump' and bool(c & {'SLIDES', 'STRETCHES'}); ok &= hit; print('ok  ' if hit else 'FAIL', g, 'broken', b, '->', sorted({f[0] for f in F}))
        for b, w in ((None, None), ('arms', 'SAME SIDE'), ('knee', 'KNEE WRONG WAY'), ('slide', 'SLIDES')):
            m = model(g, 16, b, 4.); F = check(from_colors(paint(m, 4), g, m['ground'], m['stride']), 2.)[0]; c = [f[0] for f in F]; hit = w in c if w else not c; ok &= hit; print('ok  ' if hit else 'FAIL', g, 'read from colours', b or 'clean', '->', F if not hit else c)
    x = model('walk'); x['gait'] = 'run'; F = [f[0] for f in check(x)[0]]; hit = 'NO FLIGHT' in F; ok &= hit; print('ok  ' if hit else 'FAIL', 'a walk called a run ->', F); print('SELF TEST', 'PASSED' if ok else 'FAILED'); return ok
if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('mode', choices=('joints', 'colors', 'selftest')); A.add_argument('src', nargs='?'); A.add_argument('--frames'); A.add_argument('--gait', default='walk', choices=('walk', 'run')); A.add_argument('--ground', type=float); A.add_argument('--stride', type=float); A.add_argument('--flip', action='store_true'); A.add_argument('--out', default='gait_sheet.png'); a = A.parse_args()
    if a.mode == 'selftest': sys.exit(0 if selftest() else 1)
    pics = lambda f: [(lambda i: i.transpose(Image.FLIP_LEFT_RIGHT) if a.flip else i)(Image.open(q).convert('RGBA')) for q in sorted(glob.glob(os.path.join(f, '*.png')))]
    if a.mode == 'joints': d = load(a.src); im = pics(a.frames) if a.frames else None; r = check(d)
    else:
        im = pics(a.src); assert im, 'no PNG frames in '+a.src; assert a.ground, 'give --ground: the row the feet stand on'; d = from_colors(im, a.gait, a.ground, a.stride); r = check(d, 1.6 if d['height'] > 150 else 2.)
    say(r); sheet(d, r, a.out, im); print('look at', a.out); sys.exit(1 if r[0] else 0)
