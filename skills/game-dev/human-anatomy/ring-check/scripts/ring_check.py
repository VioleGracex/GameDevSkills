"""Ring check: is a limb squashed in this pose? One command, one picture.

  python ring_check.py <model.blend|.fbx|.glb> [clip.fbx|.glb] [--action NAME] [--frame N] [--limbs arms|legs|both]
                       [--out DIR] [--armature NAME] [--skip Skirt,Cape] [--map "upperarm_l=Bone12,..."] [--samples 40]

Without --frame it looks through the whole clip and shows the worst frame. Writes <out>/rings_<limbs>.jpg and rings_<limbs>.json.
Exit: 0 no squashed limb, 1 squashed limb (red ring away from a joint), 2 not measured.
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.realpath(HERE)
while not os.path.isdir(os.path.join(GAMES, "_tools")) and os.path.dirname(GAMES) != GAMES: GAMES = os.path.dirname(GAMES)
BG, WIRE, INK = (98, 100, 107), (178, 183, 194), (235, 237, 240)
COL = {"green": (124, 200, 132), "orange": (240, 160, 60), "red": (224, 84, 70)}
W, H, S = 640, 480, 2                              # panel size, supersampling

def blender():
    for c in [os.environ.get("BLENDER_EXE"), shutil.which("blender"), "D:/steam/steamapps/common/Blender/blender.exe"] + \
             sorted(glob.glob("C:/Program Files/Blender Foundation/Blender*/blender.exe"), reverse=True):
        if c and os.path.isfile(c): return c
    sys.exit("ERROR: Blender not found; set BLENDER_EXE")
def font(z):
    for f in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, z)
        except OSError: pass
    return ImageFont.load_default()
def unit(v): return v / max(np.linalg.norm(v), 1e-9)

def panel(name, V, E, rings, right, up, box):
    """flat (orthographic) see-through view. right/up: picture axes in the world; box: points that must fit"""
    p = np.stack([box @ right, box @ up], 1); lo, hi = p.min(0), p.max(0); c = (lo + hi) / 2
    k = S * min(W / max(hi[0] - lo[0], 1e-9), H / max(hi[1] - lo[1], 1e-9)) * .84
    to = lambda q: np.stack([(q @ right - c[0]) * k + W * S / 2, H * S / 2 - (q @ up - c[1]) * k], 1)
    im = Image.new("RGB", (W * S, H * S), BG); d = ImageDraw.Draw(im)
    if E is not None:
        s = to(V); a, b = s[E[:, 0]], s[E[:, 1]]
        ok = (np.maximum(a, b) >= 0).all(1) & (np.minimum(a, b) <= [W * S, H * S]).all(1)
        for x in np.concatenate([a[ok], b[ok]], 1).tolist(): d.line(x, fill=WIRE, width=1)
    for g in ("green", "orange", "red"):            # red last, on top
        for gr, r in rings:
            if gr == g:
                q = [tuple(x) for x in to(r).tolist()]; d.line(q + q[:2], fill=COL[g], width=4 * S, joint="curve")
    im = im.resize((W, H), Image.LANCZOS); ImageDraw.Draw(im).text((12, 8), name, font=font(20), fill=INK); return im

def draw(out, limbs):
    with np.load(os.path.join(out, "data.npz")) as f: z = {k: f[k] for k in f.files}
    info = json.load(open(os.path.join(out, "rings.json"), encoding="utf-8"))
    V, E = z["V"], z["E"]; up = np.array([0., 0, 1]); left = z["left"].copy(); left[2] = 0
    left = unit(left) if np.linalg.norm(left) > 1e-6 else np.array([1., 0, 0]); fwd = np.cross(left, up)
    R = [(r["grade"], z["ring%d" % r["ring"]], r["part"]) for r in info["rings"] if "ring" in r]
    rg = [(g, p) for g, p, _ in R]; allp = np.concatenate([p for _, p in rg]); f = z["focus"]
    size = np.linalg.norm(np.ptp(np.concatenate([allp, f]), axis=0)); near = V[np.linalg.norm(V[:, None] - f[None], axis=2).min(1) < size * .22]
    both = np.concatenate([allp, f, near]); of = lambda s: [(g, p) for g, p, n in R if n.endswith(s)]
    ps = [panel("FRONT", V, E, rg, left, up, both), panel("BACK", V, E, rg, -left, up, both), panel("TOP", V, E, rg, left, -fwd, both),
          panel("LEFT SIDE", V, E, of("_l"), -fwd, up, both)]
    # rings alone, looking down each limb
    half = []
    for s in ("_l", "_r"):
        i = 0 if s == "_l" else 1; ax = unit(f[2 + i] - f[i]); u = unit(np.cross(ax, up if abs(ax[2]) < .9 else fwd))
        base = info["limbs"] == "arms" and "upperarm" or "thigh"
        rr = [(g, p) for g, p, n in R if n == base + s]
        if rr: half.append(panel("RINGS ONLY, " + ("LEFT" if s == "_l" else "RIGHT"), V, None, rr, u, np.cross(u, ax), np.concatenate([p for _, p in rr])).resize((W // 2, H // 2), Image.LANCZOS))
    mid = Image.new("RGB", (W, H), BG)
    for i, im in enumerate(half): mid.paste(im, (i * W // 2, H // 4))
    ps += [mid, panel("RIGHT SIDE", V, E, of("_r"), fwd, up, both)]
    bar = 64; sheet = Image.new("RGB", (W * 3, H * 2 + bar), BG)
    for i, im in enumerate(ps): sheet.paste(im, (i % 3 * W, i // 3 * H))
    rows = info["rings"]; bad = [r for r in rows if r["grade"] == "red" and not r["joint"]]; look = [r for r in rows if r["grade"] == "red" and r["joint"]]
    un = [r for r in rows if r["grade"] == "unmeasured"]
    word = "SQUASHED" if bad else "NOT FULLY MEASURED" if any(not r["joint"] for r in un) else "LOOK AT THE JOINT" if look else "OK"
    d = ImageDraw.Draw(sheet); d.rectangle([0, H * 2, W * 3, H * 2 + bar], fill=(40, 42, 48))
    d.text((14, H * 2 + 18), "%s   %s, frame %d%s" % (word, limbs, info["frame"], "   " + info["action"] if info["action"] else ""), font=font(24), fill=COL["red"] if bad else INK)
    d.text((W * 3 - 14, H * 2 + 21), "green 80%+ of rest shape   orange 70-80%   red under 70%", font=font(20), fill=INK, anchor="ra")
    jpg = os.path.join(out, "rings_%s.jpg" % limbs); sheet.save(jpg, quality=90)
    info["verdict"] = word; json.dump(info, open(os.path.join(out, "rings_%s.json" % limbs), "w"), indent=1)
    print("%s: %s at frame %d (%d frames checked)" % (limbs.upper(), word, info["frame"], len(info["frames_checked"])))
    for r in bad + look + [r for r in rows if r["grade"] == "orange"]:
        print("  %-6s %-11s at %.0f%%: size kept %.0f%%, roundness kept %.0f%%%s" % (r["grade"], r["part"], r["at"] * 100, r["size_kept"] * 100, r["roundness_kept"] * 100, "  (at a fold or where the limb meets the body: judge by eye)" if r["joint"] else ""))
    for r in un: print("  unmeasured %s at %.0f%%: %s" % (r["part"], r["at"] * 100, r["why"]))
    if any("clothing" in r["why"] for r in un): print("  To ignore clothes: --skip NAME. Meshes: %s. Materials: %s" % (", ".join(info["meshes"]), ", ".join(info["materials"])))
    print("  sheet: " + jpg.replace("\\", "/"))
    os.remove(os.path.join(out, "data.npz")); os.remove(os.path.join(out, "rings.json"))
    return 1 if bad else 2 if word == "NOT FULLY MEASURED" else 0

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model"); a.add_argument("clip", nargs="?", default=""); a.add_argument("--action", default=""); a.add_argument("--frame", type=int)
    a.add_argument("--limbs", choices=["arms", "legs", "both"], default="arms"); a.add_argument("--out", default=""); a.add_argument("--armature", default="")
    a.add_argument("--skip", default=""); a.add_argument("--map", default=""); a.add_argument("--samples", type=int, default=40); a = a.parse_args()
    for p in filter(None, (a.model, a.clip)):
        if not os.path.isfile(p): sys.exit("ERROR: no such file: " + p)
    model = os.path.abspath(a.model); rel = os.path.relpath(model, GAMES).replace("\\", "/").split("/") if model[:2].lower() == GAMES[:2].lower() else [".."]
    game = "" if rel[0] in ("..", "_tools", "_library", "_reference") or len(rel) < 2 else rel[1] if rel[0] == "_side" else rel[0]
    stem = os.path.splitext(os.path.basename(a.clip or model))[0]
    root = os.path.join(GAMES, *(["_side"] if rel[0] == "_side" else []), game, "_work") if game else os.path.join(tempfile.gettempdir())
    out = os.path.abspath(a.out or os.path.join(root, "ring_check", stem)); os.makedirs(out, exist_ok=True); worst = 0
    lock = os.path.join(GAMES, "_tools", "heavy_lock.py")
    for limbs in ("arms", "legs") if a.limbs == "both" else (a.limbs,):
        job = os.path.join(out, "job.json"); json.dump(dict(model=model, clip=os.path.abspath(a.clip) if a.clip else "", action=a.action, frame=a.frame, limbs=limbs,
                                                          out=out, armature=a.armature, map=a.map, skip=a.skip, samples=a.samples), open(job, "w"))
        cmd = [blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "rings_blender.py"), "--", job]
        if os.path.isfile(lock): cmd = [sys.executable, lock, "--game", game or "ring_check", "--"] + cmd
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=0x08000000 if os.name == "nt" else 0)
        log = r.stdout + r.stderr; open(os.path.join(out, "blender_%s.log" % limbs), "w", encoding="utf-8").write(log); os.remove(job)
        if "RINGS-DONE" not in log:
            print("\n".join([l for l in log.splitlines() if l.startswith(("ERROR", "heavy_lock")) or "Error" in l][-6:]) or log[-800:])
            print("NOT MEASURED. Log: " + os.path.join(out, "blender_%s.log" % limbs)); worst = 2; continue
        rc = draw(out, limbs); worst = 1 if 1 in (rc, worst) else max(rc, worst)
    return worst
if __name__ == "__main__": sys.exit(main())
