"""Ground check: does every placed object look planted in the ground, not floating, tipped over an edge or swallowed?

  python ground_check.py <Game folder or .uproject> --map L_Name[,L_Other] [--shots 8] [--apply] [--kinds my_kinds.json] [--out DIR]

Opens the map in Unreal without a window, measures the real base of every object against the ground under it and writes
<Game>/_work/ground_check/: <map>.json, <map>_map.jpg (view from above, red = worst), <map>.md (worst first).
--shots N also takes N close pictures of the worst ones. --apply lowers the ones that only need lowering and saves the map.
Exit: 0 clean, 1 faults, 2 not measured.
"""
import argparse, collections, glob, json, os, subprocess, sys, time
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.abspath(os.path.join(HERE, "../../../.."))
# first match wins; add a game's own names with --kinds (list of [kind, pattern], tried before these)
KINDS = [["flat", r"rug|carpet|tile|flagstone|cobble|space_|path|paving|plate|disc|mat_|puddle|manhole|lilypad"],
         ["plant", r"grass|flower|bush|shrub|fern|reed|bramble|cactus|crop|weed|tuft|ivy|succulent|agave|aloe"],
         ["tree", r"tree|palm|pine|oak|birch|trunk|stump|sapling"],
         ["pole", r"pole|post|pillar|column|obelisk|lamp|lantern|torch|sign|fence|mast|totem|stake|flag|banner"],
         ["rock", r"rock|boulder|stone|cliff|mesa|butte|pebble"]]
# kind: most gap at any base point (cm), least depth (cm), least depth (share of height), most depth (share of height)
RULES = {"plant": [.5, 1.5, 0, .30], "tree": [0, 4, 0, .12], "pole": [0, 5, 0, .25], "rock": [0, 3, .08, .50], "flat": [2, 0, 0, 1], "stand": [1.5, 0, 0, .15]}
SKIP = r"sky|cloud|water|river|ocean|sea_|fog|fx_|vfx|light_?beam|horizon|backdrop|distant|bird|collision|blocker|volume|waterfall"
GROUND = r"^(terrain|landscape|floor|ground|cobbles?|paving|pavement)"
COL = {"FLOAT": (255, 60, 50), "EDGE": (255, 150, 40), "SUNK": (180, 90, 255), "SWALLOWED": (180, 90, 255), "SHALLOW": (255, 220, 80), "NO GROUND": (255, 80, 200), "HELD?": (110, 170, 255), "PIERCED": (80, 220, 255), "OK": (70, 150, 85)}
BAD = ("FLOAT", "EDGE", "SUNK", "SWALLOWED", "SHALLOW", "NO GROUND")


def font(z):
    try: return ImageFont.truetype("arialbd.ttf", z)
    except OSError: return ImageFont.load_default()


def unreal_run(proj, job, out, tag, cmdlet):
    jp = os.path.join(out, "job.json"); json.dump(job, open(jp, "w", encoding="utf-8")); eng = (os.environ.get("UE_ROOT") or "D:/Unreal/UE_" + str(json.load(open(proj, encoding="utf-8-sig")).get("EngineAssociation", "5.8"))) + "/Engine/Binaries/Win64/"
    log = os.path.join(out, "unreal_%s.log" % tag); s = os.path.join(HERE, "ground_ue.py").replace("\\", "/")
    cmd = [eng + "UnrealEditor-Cmd.exe", proj, "-run=pythonscript", "-script=" + s] if cmdlet else [eng + "UnrealEditor.exe", proj, "-RenderOffscreen", "-ExecutePythonScript=" + s]
    cmd += ["-unattended", "-nosplash", "-nopause", "-Multiprocess", "-abslog=" + log]   # -Multiprocess: do not wait at start-up for other projects' builds
    if os.name == "nt":                    # opening a project while its code is being built breaks that build
        q = "@(Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'UnrealBuildTool' -and $_.CommandLine -match '%s' -and $_.ProcessId -ne $PID }).Count" % os.path.basename(proj)
        for k in range(90):
            n = subprocess.run(["powershell", "-NoProfile", "-Command", q], capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
            if n in ("", "0"): break
            if not k: print("waiting: this project's code is being built", flush=True)
            time.sleep(20)
        else: print("NOT MEASURED. The project was still being built after 30 minutes."); return False
    lock = os.path.join(GAMES, "_tools/heavy_lock.py")
    if os.path.isfile(lock): cmd = [sys.executable, lock, "--game", os.path.basename(os.path.dirname(proj)), "--max-min", "20", "--"] + cmd
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, GROUND_CHECK_JOB=jp), creationflags=0x08000000 if os.name == "nt" else 0)
    t = open(log, encoding="utf-8", errors="replace").read() if os.path.isfile(log) else r.stdout + r.stderr
    if "GROUNDCHECK DONE" not in t:
        print("\n".join([l[:300] for l in t.splitlines() if "LogPython: Error" in l or "Traceback" in l][-14:]) or (r.stdout + r.stderr)[-800:]); print("NOT MEASURED. Log: " + log); return False
    return True


def report(out, name):
    d = json.load(open(os.path.join(out, name + ".json"), encoding="utf-8")); R = d["rows"]; cnt = collections.Counter(r["v"] for r in R); cnt["PIERCED"] = sum("pierced" in r for r in R)
    bad = sorted((r for r in R if r["v"] in BAD), key=lambda r: (r["v"] == "SHALLOW", -r["cm"])); prc = sorted((r for r in R if "pierced" in r), key=lambda r: -r["pierce_cm"])
    if R:
        xs = sorted(r["x"] for r in R); ys = sorted(r["y"] for r in R); k = len(R) // 100
        x0, x1, y0, y1 = xs[k], xs[-1 - k], ys[k], ys[-1 - k]; s = 1300 / max(x1 - x0, y1 - y0, 1); W, H = int((y1 - y0) * s) + 100, int((x1 - x0) * s) + 100
        W = max(W, 1000); im = Image.new("RGB", (W, H + 70), (26, 28, 34)); g = ImageDraw.Draw(im); P = lambda r: ((r["y"] - y0) * s + 50, H - 50 - (r["x"] - x0) * s + 70)
        for r in sorted(R, key=lambda r: (r["v"] != "OK", r["cm"])):
            x, y = P(r); v = r["v"]; q = 2 if v == "OK" else 4 + min(14, abs(r["cm"]) ** .5 * 1.6); g.ellipse([x - q, y - q, x + q, y + q], fill=COL[v])
        for r in prc: x, y = P(r); g.ellipse([x - 9, y - 9, x + 9, y + 9], outline=COL["PIERCED"], width=2)
        for i, r in enumerate(bad[:20], 1): x, y = P(r); g.text((x + 8, y - 9), str(i), font=font(16), fill="white")
        g.text((14, 8), "%s: %d checked, from above" % (name, d["checked"]), font=font(24), fill="white"); x = 14
        for v in COL:
            if cnt[v]: t = "%s %d" % (v, cnt[v]); g.ellipse([x, 45, x + 12, 57], fill=COL[v]); g.text((x + 17, 42), t, font=font(16), fill="white"); x += 32 + g.textlength(t, font=font(16))
        im.save(os.path.join(out, name + "_map.jpg"), quality=88)
    L = ["# Ground check: " + name, "", "%d placed, %d checked%s." % (d["total"], d["checked"], ", %d repeated instances sampled out" % d["not_checked"] if d["not_checked"] else ""),
         "Counts: " + ", ".join("%s %d" % c for c in cnt.most_common() if c[1]), "", "| # | Object | Kind | Fault | cm | What is wrong | Fix | Where (x, y, z) |", "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(bad[:150], 1): L.append("| %d | %s | %s | %s | %s | %s | %s%s | %d, %d, %d |" % (i, r["name"], r["kind"], r["v"], r["cm"], r["why"], r.get("fix", ""), " (done)" if r.get("applied") else "", r["x"], r["y"], r["z"]))
    if prc: L += ["", "## Standing inside something else", "| Object | Into | cm |", "|---|---|---|"] + ["| %s | %s | %s |" % (r["name"], r["pierced"], r["pierce_cm"]) for r in prc[:60]]
    held = [r for r in R if r["v"] == "HELD?"]
    if held: L += ["", "## Off the ground, held by something? Look at these"] + ["- %s: %s" % (r["name"], r["why"]) for r in held[:40]]
    box = {r["name"] for r in R if r["how"] == "box"}
    if box: L += ["", "Measured from the box only (less exact): " + ", ".join(sorted(box)[:20])]
    L += ["", "Not checked by design: " + ", ".join(sorted(d["skipped"])[:40])]
    open(os.path.join(out, name + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("%s: %d checked. %s" % (name, d["checked"], ", ".join("%s %d" % c for c in cnt.most_common() if c[1])))
    kinds = collections.Counter((r["name"].split("(")[-1].rstrip(")"), r["v"]) for r in bad)
    for (m, v), n in kinds.most_common(12): print("  %4d x %-10s %s" % (n, v, m))
    if d["notes"] and box: print("  note:", d["notes"])
    return bad, prc


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("project"); a.add_argument("--map", required=True); a.add_argument("--shots", type=int, default=0); a.add_argument("--apply", action="store_true"); a.add_argument("--kinds", default="")
    a.add_argument("--out", default=""); a.add_argument("--max-instances", type=int, default=1500); a.add_argument("--report-only", action="store_true"); a = a.parse_args()
    p = a.project if os.path.exists(a.project) else os.path.join(GAMES, a.project); up = [p] if p.endswith(".uproject") else glob.glob(os.path.join(p, "*.uproject"))
    if not up: sys.exit("ERROR: no .uproject in " + p)
    proj = os.path.abspath(up[0]).replace("\\", "/"); root = os.path.dirname(proj); out = os.path.abspath(a.out or os.path.join(root, "_work/ground_check")).replace("\\", "/"); os.makedirs(out, exist_ok=True); maps = []
    for m in a.map.split(","):
        if m.startswith("/") or m == "SELFTEST": maps.append(m); continue
        f = [x for x in glob.glob(root + "/Content/**/" + m + ".umap", recursive=True)]
        if not f: sys.exit("ERROR: no map named " + m)
        maps.append("/Game/" + os.path.relpath(f[0], root + "/Content").replace("\\", "/")[:-5])
    kinds = (json.load(open(a.kinds, encoding="utf-8")) if a.kinds else []) + KINDS
    job = dict(mode="check", maps=maps, out=out, kinds=kinds, rules=RULES, skip=SKIP, ground=GROUND, apply=a.apply, max_instances=a.max_instances)
    if not a.report_only and not unreal_run(proj, job, out, "check", True): return 2
    if maps == ["SELFTEST"]:
        rows = json.load(open(out + "/SELFTEST.json", encoding="utf-8"))["rows"]; miss = 0
        for r in rows:
            if r["i"] >= 0: r["name"] = ("Scattered_OK", "Scattered_FLOAT")[r["i"]]
            n = r["name"].split(" (")[0]; got = "PIERCED" if "pierced" in r else r["v"].replace(" ", "").rstrip("?"); want = n.split("_")[1]
            if want == "through": continue
            miss += got != want; print("%-6s %-20s got %-10s %s" % ("ok" if got == want else "WRONG", n, got, r["why"]))
        print("self test: %d of %d wrong" % (miss, len(rows) - 1), json.load(open(out + "/SELFTEST.json", encoding="utf-8"))["notes"] or ""); return int(miss > 0)
    worst = 0; shots = {}
    for m in maps:
        n = m.rsplit("/", 1)[-1]; bad, prc = report(out, n); worst = worst or bool(bad or prc); pick = []; seen = collections.Counter()
        for i, r in enumerate(bad + prc, 1):       # not eight pictures of the same model
            k = r["name"].split("(")[-1]
            if len(pick) < a.shots and seen[k] < 2: seen[k] += 1; pick.append(dict(r, file="%s/%s_%02d_%s.png" % (out, n, i, r["v"].replace(" ", ""))))
        if pick: shots[m] = pick
        print("  list and map: %s/%s.md, %s_map.jpg" % (out, n, n))
    if shots:
        job.update(mode="shots", shots=shots)
        if unreal_run(proj, job, out, "shots", False):
            for m, pk in shots.items():
                T = [(r, Image.open(r["file"]).convert("RGB").resize((640, 360))) for r in pk if os.path.isfile(r["file"])]
                if not T: continue
                sh = Image.new("RGB", (1280, 400 * ((len(T) + 1) // 2)), (26, 28, 34)); g = ImageDraw.Draw(sh)
                for i, (r, im) in enumerate(T): x, y = i % 2 * 640, i // 2 * 400; sh.paste(im, (x, y + 40)); g.text((x + 8, y + 4), r["name"][:58], font=font(15), fill="white"); g.text((x + 8, y + 21), ("%s: %s" % (r["v"], r["why"]))[:84], font=font(13), fill=COL[r["v"]])
                f = "%s/%s_shots.jpg" % (out, m.rsplit("/", 1)[-1]); sh.save(f, quality=88); print("  pictures: " + f)
    return 1 if worst else 0


if __name__ == "__main__": sys.exit(main())
