"""Whole-body squish test: rings on arms, legs, stomach and chest, in 16 hard test poses and in every clip of the file.

  python body_rings.py <model.fbx|.blend|.glb> [more models...] [--skip hair,eye,beard] [--out DIR] [--samples 12] [--redraw]

Each ring is drawn on the skin at rest and follows that skin. Limits per body part: squish_limits.json.
Writes per model <out>/body_rings.jpg, body_rings.json (all numbers) and prints the red places. Exit 0 none, 1 squashed, 2 not measured."""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ring_check as RC
GAMES = RC.GAMES; LIMF = os.path.join(HERE, "squish_limits.json"); LIM = json.load(open(LIMF, encoding="utf-8")); COL = RC.COL; W, H, S = 520, 520, 2
def grade(k, z): return "red" if k < LIM[z]["red"] else "orange" if k < LIM[z]["ok"] else "green"
def panel(V, z, rings, grades, view, box, solid, title):
    fwd, right = z["fwd"], z["right"]; up = np.array([0, 0, 1.]); r, d = {"front": (-right, fwd), "back": (right, -fwd), "side": (-fwd, -right)}[view]   # r = picture right, d = towards the camera
    c = (box.min(0) + box.max(0)) / 2; ext = max(np.ptp(box @ r), np.ptp(box @ up)); k = S * min(W, H) * .86 / ext
    to = lambda q: np.stack([(q - c) @ r * k + W * S / 2, H * S / 2 - (q - c) @ up * k], 1); im = Image.new("RGB", (W * S, H * S), RC.BG); dr = ImageDraw.Draw(im); s = to(V); F = z["F"]
    if solid:
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); L = d * .75 + up * .5 - r * .4; L /= np.linalg.norm(L); sh = .32 + .62 * np.clip(n @ L, 0, 1)
        base = np.array([(214, 186, 166), (110, 118, 132), (120, 92, 72), (96, 108, 128), (150, 140, 130)])[np.minimum(z["FM"], 4)]
        dep = V[F].mean(1) @ d; vis = np.where((n @ d > 0) & (np.abs(s[F].mean(1) - np.array([W, H]) * S / 2) < np.array([W, H]) * S * .6).all(1))[0]; vis = vis[dep[vis].argsort()]; tri = s[F[vis]].reshape(-1, 6).tolist(); cs = (base[vis] * sh[vis, None]).astype(int)
        for t, q in zip(tri, cs.tolist()): dr.polygon(t, fill=tuple(q))
    else:
        E = z["E"]; a, b = s[E[:, 0]], s[E[:, 1]]; o = (np.maximum(a, b) >= 0).all(1) & (np.minimum(a, b) <= [W * S, H * S]).all(1)
        for x in np.concatenate([a[o], b[o]], 1).tolist(): dr.line(x, fill=(150, 155, 166), width=1)
        for g in ("green", "orange", "red"):
            for p, q in zip(rings, grades):
                if q == g: t = [tuple(x) for x in to(p).tolist()]; dr.line(t + t[:2], fill=COL[g], width=3 * S, joint="curve")
    im = im.resize((W, H), Image.LANCZOS); ImageDraw.Draw(im).text((10, 8), title, font=RC.font(17), fill=RC.INK); return im
def report(out, name):
    j = json.load(open(os.path.join(out, "body_rings.json"), encoding="utf-8")); z = {k: v for k, v in np.load(os.path.join(out, "data.npz")).items()}; D = z["D"]; keys = j["keys"]; Z = j["zones"]; Sm = j["samples"]; P = len(j["poses"])
    kept = D[:, :, :2].min(2); nm = lambda i: Sm[i][0].split("|")[-1] + ("" if Sm[i][1] < 0 else " f%d" % Sm[i][1]); rows = []
    for i, k in enumerate(keys):
        red = [n for n in range(len(Sm)) if kept[n, i] < LIM[Z[i]]["red"]]; w = int(kept[:, i].argmin()); wc = P + int(kept[P:, i].argmin()) if len(Sm) > P else w
        rows.append(dict(part=k[0], at=k[1], zone=Z[i], kept=round(float(kept[w, i]), 3), where=nm(w), grade=grade(kept[w, i], Z[i]), kept_in_clips=round(float(kept[wc, i]), 3), clip=nm(wc), clip_grade=grade(kept[wc, i], Z[i]), biggest=round(float(D[:, i, 0].max()), 2), swollen=bool(D[:, i, 0].max() > LIM[Z[i]]["swollen"]), red_in=sorted({Sm[n][0].split("|")[-1] for n in red})))
    ps = []; done = set()
    for g, i in zip(z["wk"], z["wv"]):
        i = int(i); part, lab = str(g).split("|")[0], str(g).split("|")[-1]; part = {"arm": "arm", "thigh": "leg", "hips": "trunk"}[part]
        c = [n for n, k in enumerate(keys) if re.search({"arm": "arm", "leg": "thigh|calf", "trunk": "hips|stomach|chest"}[part], k[0])]; V = z["M%d" % i].astype(float)
        pts = [V[z["r%d_0" % n]] + (V[z["r%d_1" % n]] - V[z["r%d_0" % n]]) * z["r%d_2" % n][:, None] for n in c]; gr = [grade(kept[i, n], Z[n]) for n in c]; box = np.concatenate(pts); t = "%s: %s" % (part.upper(), nm(i))
        ps.append([panel(V, z, pts, gr, "front", box, False, t + "  front"), panel(V, z, pts, gr, "front", box, True, "same, skin"), panel(V, z, pts, gr, "side", box, False, "side"), panel(V, z, pts, gr, "side", box, True, "same, skin")])
    sh = Image.new("RGB", (W * 4, H * len(ps) + 40), RC.BG)
    for y, r in enumerate(ps):
        for x, im in enumerate(r): sh.paste(im, (x * W, y * H))
    ImageDraw.Draw(sh).text((12, H * len(ps) + 8), "%s   green = keeps its size, orange = look, red = squashed (limits per body part)" % name, font=RC.font(19), fill=RC.INK); sh.save(os.path.join(out, "body_rings.jpg"), quality=88)
    j["rows"] = rows; json.dump(j, open(os.path.join(out, "body_rings.json"), "w", encoding="utf-8"), indent=1); bad = [r for r in rows if r["grade"] == "red"]
    print("%s: %s, %d of %d rings squashed%s" % (name, "SQUASHED" if bad else "OK", len(bad), len(rows), "   not measured: " + ", ".join(j["unmeasured"]) if j["unmeasured"] else ""))
    for r in bad: print("   %-10s %2.0f%%  keeps %2.0f%% in %-20s clips: %2.0f%% %-18s red in: %s" % (r["part"], r["at"] * 100, r["kept"] * 100, r["where"], r["kept_in_clips"] * 100, r["clip"], ", ".join(r["red_in"])))
    for r in rows:
        if r["swollen"]: print("   %-10s %2.0f%%  swells to %.0f%%" % (r["part"], r["at"] * 100, r["biggest"] * 100))
    return 1 if bad else 0
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("models", nargs="+"); a.add_argument("--skip", default="hair,eye,beard,lash,brow"); a.add_argument("--out", default=""); a.add_argument("--samples", type=int, default=12); a.add_argument("--redraw", action="store_true", help="only draw and grade again from the saved measurement"); a = a.parse_args(); rc = 0
    for m in a.models:
        m = os.path.abspath(m); name = os.path.splitext(os.path.basename(m))[0]; rel = os.path.relpath(m, GAMES).replace("\\", "/").split("/"); root = os.path.join(GAMES, *(rel[:2] if rel[0] == "_side" else rel[:1]), "_work", "ring_check", "body"); game = rel[1] if rel[0] == "_side" else rel[0]; out = os.path.abspath(os.path.join(a.out or root, name)); os.makedirs(out, exist_ok=True)
        if not a.redraw:
            job = os.path.join(out, "job.json"); json.dump(dict(model=m, out=out, skip=a.skip, samples=a.samples, limits=LIMF, joint_check=os.path.join(GAMES, "_tools", "anatomy_gate", "joint_check.py")), open(job, "w"))
            r = subprocess.run([sys.executable, os.path.join(GAMES, "_tools", "heavy_lock.py"), "--game", game, "--", RC.blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "body_rings_blender.py"), "--", job], capture_output=True, text=True, encoding="utf-8", errors="replace"); log = r.stdout + r.stderr; open(os.path.join(out, "log.txt"), "w", encoding="utf-8").write(log)
            if "BODY-RINGS-DONE" not in log: print(name + ": NOT MEASURED\n" + log[-600:]); rc = 2; continue
        rc = max(rc, report(out, name))
    return rc
if __name__ == "__main__": sys.exit(main())
