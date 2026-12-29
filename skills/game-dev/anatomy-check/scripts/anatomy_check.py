"""Every anatomy check on one character, in one run, with one report.

  python anatomy_check.py <model.blend|.fbx|.glb> [clip.fbx ...] [options]

  --body human|arms|other   default: what the game's gate file says, else human. arms = first-person arms, other = animal or machine (give --joints)
  --joints spec.json        joints of an animal or machine: [{"name","bone","axis","min","max"}]
  --prop NAME [--prop ..]   held item meshes. Items hanging on a hand bone are found without it
  --side l|r|b              hand that holds them (b = both), when it is not clear from the file
  --grip hold|pinch         default hold
  --actions "a,b"           only these clips
  --armature NAME           when the file has several
  --only / --skip LIST      run some parts: range (rom), clips, twist, rings, color, flicker, hands (grip); or a group: clipping, motion, body
  --pictures N              clips that get colour sheets, worst first (default 6, 0 = all)
  --full                    every clip in the colour sheets and 9 grip moments per clip instead of 3. Slow: before a review or release
  --out DIR   --open        report folder (default <Game>/_work/anatomy_check/<model>) / open the page at the end

Writes <out>/report.html and <out>/summary.json. Exit 0 = every check ran and found nothing, 1 = faults, 2 = something could not be checked.
A check that crashed, timed out or had nothing to read is NOT CHECKED, never a pass. All limits come from the tools' own files."""
import argparse, glob, html, io, json, os, re, shutil, subprocess, sys, time, contextlib
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(os.path.dirname(HERE)); GAMES = os.path.dirname(os.path.dirname(SK)); VERSION = "1.0.2"
ALIAS = {"rom": "range", "joints": "clips", "limits": "clips", "ring": "rings", "squash": "rings", "colour": "color", "sheets": "color", "zfight": "flicker", "z-fighting": "flicker", "grip": "hands", "hand": "hands", "studio": "hands",
         "clipping": "clips,color,flicker,hands", "motion": "clips,twist,rings,color", "body": "range,rings,color,flicker", "all": "range,clips,twist,rings,color,flicker,hands"}
def parts(t):
    out = []
    for w in [x for x in re.split(r"[,\s]+", t.lower()) if x]:
        for k in ALIAS.get(w, w).split(","):
            if k not in NAMES: print("NOT CHECKED: there is no check called '%s'. Checks: %s. Other names: %s" % (w, ", ".join(NAMES), ", ".join(ALIAS))); sys.exit(2)
            out.append(k)
    return out
def first(*c): return next((p for p in c if p and os.path.exists(p)), None)
T = lambda *p: os.path.join(GAMES, "_tools", *p); A = lambda *p: os.path.join(SK, "human-anatomy", *p)
LOCK = first(T("heavy_lock.py"))
NAMES = dict(range="Range of motion", clips="Clips inside joint limits", twist="Arm and wrist twist", rings="Rings (squashed limbs)", color="Colour sheets and clipping", flicker="Surfaces that flicker or cut through", hands="Hand grip (Hand Studio)")
WHY = dict(range="Every joint bent to its full range, plus joint distances, shoulders and skin weights.", clips="Every frame of every clip: joint limits, pops, body parts through each other, floating or sunk feet.",
           twist="Roll of the upper arm, forearm and hand in every frame.", rings="Rings round arms, legs, stomach and chest in 16 hard poses and in every clip. Red = lost too much size.",
           color="Each limb in its own flat colour from several sides. Red circles mark limbs inside the body and items inside the body.", flicker="Two surfaces at almost the same depth, at rest and in the clips.",
           hands="Skin against the held item: contact, wrap, and nothing passing through.")
def find_blender():
    c = [os.environ.get("BLENDER_EXE"), os.environ.get("BLENDER"), shutil.which("blender"), "D:/steam/steamapps/common/Blender/blender.exe", "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe", "/Applications/Blender.app/Contents/MacOS/Blender"]
    c += sorted(glob.glob("C:/Program Files/Blender Foundation/*/blender.exe"), reverse=True); b = first(*c)
    return b or sys.exit("Blender not found. Set BLENDER_EXE to the full path of blender.exe.")
def args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a = p.add_argument
    a("model"); a("clips", nargs="*"); a("--body", choices=["auto", "human", "arms", "other"], default="auto"); a("--joints"); a("--prop", action="append", default=[]); a("--side", choices=["l", "r", "b"]); a("--grip", choices=["hold", "pinch"], default="hold")
    a("--actions", default=""); a("--armature", default=""); a("--only", default=""); a("--skip", default=""); a("--pictures", type=int, default=6); a("--out", default=""); a("--game", default=""); a("--open", action="store_true"); a("--no-queue", action="store_true"); a("--full", action="store_true"); z = p.parse_args(); z.want = [k for k in NAMES if (not z.only or k in parts(z.only)) and k not in parts(z.skip)]
    if not z.want: print("NOT CHECKED: no check is left to run"); sys.exit(2)
    if z.full: z.pictures = 0
    return z
class Run:
    def __init__(s, a):
        s.a = a; s.model = os.path.abspath(a.model); s.name = os.path.splitext(os.path.basename(s.model))[0]
        for f in [s.model, *a.clips]:
            bad = "no such file" if not os.path.isfile(f) else "" if f.lower().endswith((".blend", ".fbx", ".glb", ".gltf")) else "cannot read this kind of file; use .blend, .fbx, .glb or .gltf"
            if bad: print("NOT CHECKED: %s: %s" % (f, bad)); sys.exit(2)      # said at once, not after a wait in the queue
        rel = os.path.relpath(s.model, GAMES).replace("\\", "/").split("/") if s.model[:2].lower() == GAMES[:2].lower() else [".."]
        s.root = os.path.join(GAMES, *(rel[:2] if rel[0] == "_side" else rel[:1])) if rel[0] != ".." and len(rel) > 1 else None
        up = os.path.dirname(s.model)
        while not s.root and os.path.dirname(up) != up:          # a game in an archive or on another drive keeps its own limits too
            if os.path.isfile(os.path.join(up, "Docs", "anatomy", "gate.json")): s.root = up
            up = os.path.dirname(up)
        s.game = a.game or (os.path.basename(s.root) if s.root else "AnatomyCheck")
        s.out = os.path.abspath(a.out or os.path.join(s.root or os.path.dirname(s.model), "_work", "anatomy_check", s.name)); s.b = find_blender(); s.res = {}; s.faults = []; s.t0 = time.time()
        g = os.path.join(s.root or "", "Docs", "anatomy", "gate.json"); s.rom = "v2"; body = "human"
        if s.root and os.path.isfile(g):
            G = json.load(open(g, encoding="utf-8")); s.rom = "v2" if G.get("rom") == "v2" else "v1"                    # a game keeps the limits it was approved with
            body = next((c["body"] for c in G.get("cast", {}).values() if c.get("body") and any(os.path.basename(f) == os.path.basename(s.model) for f in c.get("rig", {}))), body)
        if a.body == "auto": a.body = body
    def sub(s, k, clean=True):
        d = os.path.join(s.out, k)
        if clean: shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True); return d
    def go(s, k, cmd, minutes=15, env=None):
        log = os.path.join(s.out, k, "log.txt")
        with open(log, "a", encoding="utf-8") as f:
            try: rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=minutes * 60, env=dict(os.environ, BLENDER_EXE=s.b, BLENDER=s.b, PYTHONIOENCODING="utf-8", **(env or {})), creationflags=0x08000000 if os.name == "nt" else 0).returncode
            except subprocess.TimeoutExpired: f.write("\nTIMEOUT\n"); rc = -9
        return rc, open(log, encoding="utf-8", errors="replace").read()
    def bl(s, script, *x): return [s.b, "-b", "--factory-startup", "-P", script, "--", *map(str, x)]
    def put(s, k, state, note="", sheets=(), faults=()):
        s.res[k] = dict(state=state, note=note, sheets=[os.path.relpath(p, s.out).replace("\\", "/") for p in sheets if os.path.isfile(p)], count=len(faults)); s.faults += [dict(f, check=k) for f in faults]
        print("  %-38s %-12s %s" % (NAMES[k], state, note or (("%d to fix" % len(faults)) if faults else "")), flush=True)
    def why(s, log):
        L = [l.strip() for l in log.splitlines() if re.search(r"error|cannot|not found|TIMEOUT|refus|missing", l, re.I) and "ACCESS_VIOLATION" not in l]; return (L[-1] if L else "it ended early")[:220]
def clip_of(r, text):
    """clip name as the report uses it, from 'file.fbx / Action.001' or an action name"""
    t = re.sub(r"\.\d{3}$", "", text.split(" / ")[-1].strip()); C = r.info["clips"]
    if t in C: return t
    stem = os.path.splitext(text.split(" / ")[0].strip())[0]
    return stem if stem in C else next((c for c in C if c.startswith(stem + " ") and c.endswith(t)), t)

# ---------------------------------------------------------------- the checks
def joint(r, mode):
    k = "range" if mode == "model" else "clips"; d = r.sub(k); tool = first(T("anatomy_gate", "joint_check%s.py" % ("" if r.rom == "v2" else "_v1")), A("rom-check", "scripts", "joint_check.py")); m = os.path.join(r.out, "model.blend"); C = r.info["clips"]
    if mode == "clips" and not C: return r.put(k, "NOT CHECKED" if r.info["lost"] else "NOT NEEDED", "; ".join(r.info["lost"]) or "no clip in the file and none given")
    if r.a.body == "other" and not r.a.joints and mode == "model": return r.put(k, "NOT CHECKED", "an animal or machine needs its joint list: --joints spec.json")
    x = [mode, m, d, "--body", r.a.body] + (["--joints", os.path.abspath(r.a.joints)] if r.a.joints and mode == "model" else [])
    if mode == "clips":
        files = [os.path.abspath(p) for p in r.a.clips]; inside = any(p == r.info["model"] for p in r.info["source"].values()); x += ([m] if inside or r.a.actions else files if files else [m])
        if inside and files and not r.a.actions: pass                    # model.blend holds every clip, the given files too
    rc, log = r.go(k, r.bl(tool, *x)); j = os.path.join(d, "result.json")
    if not os.path.isfile(j): return r.put(k, "NOT CHECKED", r.why(log))
    j = json.load(open(j, encoding="utf-8")); F = []
    for t in j["fails"]:
        if "crashed" in t: return r.put(k, "NOT CHECKED", t[:220])
        g = re.match(r"(.+?) frame (-?\d+): (.+)", t, re.S)
        F.append(dict(clip=clip_of(r, g[1]), frame=int(g[2]), text=g[3]) if g else dict(text=t))
    if F and all("cannot find these joints" in f["text"] or "missing joints" in f["text"] for f in F): return r.put(k, "NOT CHECKED", F[0]["text"][:220])
    note = "; ".join(r.info["lost"]) if mode == "clips" else ""
    if mode == "clips" and not note and r.a.body == "other": return r.put(k, "FAIL" if F else "LOOK", "an animal or machine: joints that come apart, change size or snap were judged. How far each joint may bend was not: judge that in the pictures", [], F)
    r.put(k, "FAIL" if F else "NOT CHECKED" if note else "PASS", note or ("limits %s" % r.rom if not F else ""), [os.path.join(d, p) if not os.path.isabs(p) else p for p in j.get("sheets", [])] or sorted(glob.glob(d + "/*.jpg")), F)
def twist(r):
    d = r.sub("twist"); C = r.info["clips"]
    if not C: return r.put("twist", "NOT NEEDED", "no clips")
    rc, log = r.go("twist", r.bl(first(T("twist_check.py"), A("rom-check", "scripts", "twist_check.py")), os.path.join(r.out, "model.blend"))); F = []
    seen = len({m[1] for m in re.finditer(r"^  (.{28}) .{24} max twist", log, re.M)})
    if "TWIST-UNKNOWN" in log or not re.search(r"TWIST-(OK|FAIL total)", log): return r.put("twist", "NOT CHECKED", r.why(log))
    if not seen: return r.put("twist", "NOT CHECKED", "no arm bones recognised by name")
    for m in re.finditer(r"^TWIST-FAIL .+?model\.blend (.+) f(-?\d+) (\S+) (.+)$", log, re.M):
        t = "%s %s" % (m[3], m[4].replace("deg", "°")); F.append(dict(clip=clip_of(r, m[1]), frame=int(m[2]), text=t))
    fp = r.a.body == "arms"                                                                       # first-person arms often rest with bent wrists, so roll counted from rest is only a hint
    for f in F: f["look"] = fp
    r.put("twist", ("LOOK" if fp else "FAIL") if F else "PASS", "counted from the rest pose of the arms; look at the pictures" if F and fp else "", [], F)
def rings(r):
    d = r.sub("rings")
    if r.a.body == "other": return r.put("rings", "NOT NEEDED", "made for a human body; look at the range-of-motion pictures")
    m = os.path.join(r.out, "model.blend"); S = A("ring-check", "scripts")
    if r.a.body == "arms":
        F, sh, bad, none = [], [], [], set()
        for c in list(r.info["clips"]) or [""]:
            o = os.path.join(d, re.sub(r"\W+", "_", c) or "pose"); rc, log = r.go("rings", [sys.executable, os.path.join(S, "ring_check.py"), m, "--limbs", "arms", "--out", o] + (["--action", c] if c else [])); sh += glob.glob(o + "/**/rings_arms.jpg", recursive=True)
            no = set(re.findall(r"unmeasured (\S+) at", log)); none |= {x for x in no if not re.search(r"^\s*%s\s" % re.escape(x), log, re.M)}
            if rc not in (0, 1) and not (no and glob.glob(o + "/**/rings_arms.jpg", recursive=True)): bad.append(c)
            for j in glob.glob(o + "/**/rings*.json", recursive=True):
                j = json.load(open(j, encoding="utf-8")); F += [dict(clip=c, frame=j["frame"], text="%s is squashed at %d%% of its length: keeps %d%%" % (x["part"], x["at"] * 100, x["kept"] * 100)) for x in j.get("rings", []) if x.get("grade") == "red"]
        return r.put("rings", "FAIL" if F else "NOT CHECKED" if bad else "PASS", ("could not measure: " + ", ".join(bad)) if bad else ("no skin to measure on: " + ", ".join(sorted(none))) if none else "", sh, F)
    sys.path.insert(0, S); import body_rings as RB
    job = os.path.join(d, "job.json"); json.dump(dict(model=m, out=d, skip="hair,eye,beard,lash,brow", samples=12, limits=RB.LIMF, joint_check=first(T("anatomy_gate", "joint_check.py"), A("rom-check", "scripts", "joint_check.py"))), open(job, "w"))
    rc, log = r.go("rings", [r.b, "-b", "--factory-startup", "-P", os.path.join(S, "body_rings_blender.py"), "--", job])
    if "BODY-RINGS-DONE" not in log: return r.put("rings", "NOT CHECKED", r.why(log))
    with contextlib.redirect_stdout(io.StringIO()) as t: RB.report(d, r.name)
    open(os.path.join(d, "log.txt"), "a", encoding="utf-8").write(t.getvalue()); j = json.load(open(os.path.join(d, "body_rings.json"), encoding="utf-8")); F = []
    for x in j["rows"]:
        P = "%s ring at %d%%" % (x["part"], x["at"] * 100)
        if x["clip_grade"] == "red" and r.info["clips"]:
            q = re.match(r"(.+?)(?: f(-?\d+))?$", x["clip"]); F.append(dict(clip=clip_of(r, q[1]), frame=int(q[2] or 0), text="%s squashed: keeps %d%% of its size" % (P, x["kept_in_clips"] * 100)))
        elif x["grade"] == "red": F.append(dict(look=bool(r.info["clips"]), text="%s squashed in the test pose '%s': keeps %d%% of its size%s" % (P, x["where"], x["kept"] * 100, " (not in the clips given)" if r.info["clips"] else "")))
    r.put("rings", "FAIL" if any(not f.get("look") for f in F) else "NOT CHECKED" if j["unmeasured"] else "LOOK" if F else "PASS", ("not measured: " + ", ".join(j["unmeasured"])) if j["unmeasured"] else "", [os.path.join(d, "body_rings.jpg")], F)
def flicker(r):
    d = r.sub("flicker"); tool = first(T("zfight", "zfight_check.py"), os.path.join(HERE, "tools", "zfight_check.py"))
    if not tool: return r.put("flicker", "NOT CHECKED", "zfight_check.py is not on this computer")
    n = max([b - a + 1 for a, b in r.info["clips"].values()] or [1]); step = max(4, sum(b - a + 1 for a, b in r.info["clips"].values()) // 40)
    j = os.path.join(d, "found.json"); rc, log = r.go("flicker", r.bl(tool, os.path.join(r.out, "model.blend"), "--json", j, *(["--check-clips", "--frame-step", step] if r.info["clips"] else [])))
    if not os.path.isfile(j): return r.put("flicker", "NOT CHECKED", r.why(log))
    seen = {}
    for x in [y for v in json.load(open(j)).values() for y in v]:
        k = tuple(sorted((x["a"], x["b"]))); c = clip_of(r, x["action"]) if x.get("action") else None; q = seen.setdefault((k, c), dict(clip=c, frame=x.get("frame"), n=0, gap=9e9))
        q["n"] += 1
        if x["gap_cm"] < q["gap"]: q.update(gap=x["gap_cm"], frame=x.get("frame"))
    rest = {k: q["n"] for (k, c), q in seen.items() if c is None}; F = []
    for (k, c), q in seen.items():
        if c and q["n"] <= rest.get(k, 0) * 1.5: continue                    # listed for the rest pose already, unless the clip makes it clearly worse
        F.append(dict(clip=c, frame=q["frame"], look=True, text="%s and %s: %d places almost at one depth (closest %.2f cm)" % (*k, q["n"], q["gap"])))
    r.put("flicker", "LOOK" if F else "PASS", "", [], F)
def color(r):
    d = r.sub("color"); C = r.info["clips"]; h = r.info["height"] / 1.75; bad = {}
    for f in r.faults:
        if f.get("clip") in C and f.get("frame") is not None: bad.setdefault(f["clip"], {}).setdefault(int(f["frame"]), 0); bad[f["clip"]][int(f["frame"])] += 1
    order = sorted(C, key=lambda c: -sum(bad.get(c, {}).values())); pick = order[:r.a.pictures] if r.a.pictures else order
    body = dict(name="body", focus=["hero:@spine"], scale=(2.9 if r.a.body == "other" else 2.1) * h, views=["front", "left", "behind_3q"], xray=["front"]); hands = dict(name="hands", focus=["hero:@hand_L", "hero:@hand_R"], scale=1.0 * h, views=["front", "left", "right", "above"], xray=["above"]); legs = dict(name="legs", focus=["hero:@shin_L", "hero:@shin_R"], scale=1.2 * h, views=["front", "left", "right"])
    one = [dict(name="hand_" + n, focus=["hero:@hand_" + k], scale=.5 * h, views=["front", n, "above"]) for n, k in (("left", "L"), ("right", "R"))]      # empty hands: each close up, wherever the arms are
    if r.info["props"]: hands["fit"] = True
    areas = {"human": [body, *([hands] if r.info["props"] else one), legs], "arms": [hands], "other": [body]}[r.a.body]
    if r.a.body == "arms": hands.update(views=["behind", "left", "right", "above"], fit=True)
    ph = [dict(name="00_rest", frames=[0], areas=[dict(areas[0])])] if r.a.body != "arms" or not C else []; names = {"00_rest": "rest"}
    for i, c in enumerate(pick, 1):
        a, b = C[c]; w = []
        for f in sorted(bad.get(c, {}), key=lambda f: -bad[c][f]):
            if len(w) < 2 and all(abs(f - x) >= 6 for x in w): w.append(f)              # two different moments, not neighbours
        fs = sorted({min(max(f, a), b) for f in w + [a] + [m for m in [(a + b) // 2] if all(abs(m - x) >= 6 for x in w)]} | ({b} if len(w) < 2 else set())); n = "%02d_%s" % (i, re.sub(r"[^A-Za-z0-9]+", "_", c)[:40]); names[n] = c
        ph.append(dict(name=n, actions={"hero": c}, frames=fs, areas=areas, held=[dict(prop=p, by={"l": "hand_L", "r": "hand_R"}.get(s, "hands")) for p, s in r.info["props"].items()]))
    cfg = dict(out=d, blend=os.path.join(r.out, "model.blend"), fps=r.info["fps"], tile_px=480, characters=[dict(name="hero", armature=r.info["armature"])], limits=dict.fromkeys(("wrist_bend_deg", "elbow_bend_deg", "knee_bend_deg"), 999) if r.a.body == "other" else {}, props=list(r.info["props"]), phases=ph)
    json.dump(cfg, open(os.path.join(d, "job.json"), "w"), indent=1); S = A("color-sheets", "scripts")
    rc, log = r.go("color", r.bl(os.path.join(S, "colorsheet.py"), "render", "--config", os.path.join(d, "job.json")), 25)
    if not re.search(r"^OUT ", log, re.M): return r.put("color", "NOT CHECKED", r.why(log))
    J = json.load(open(os.path.join(d, "findings.json"))); val = lambda x: x.get("value_cm", x.get("value_deg", 0)); rest = {(x["kind"], x["part"]): val(x) for x in J["findings"] if x["phase"] == "00_rest"}; worst = {}
    for x in J["findings"]:
        q = (x["kind"], x["part"]); k = (x["phase"], *q)
        if x["phase"] != "00_rest" and q in rest and val(x) <= rest[q] * 1.25 + .5: continue            # the same overlap is there at rest: listed once
        if k not in worst or val(x) > val(worst[k]): worst[k] = x
    say = dict(limb_in_body="%s goes %s cm into %s", self_clip="%s goes %s cm into its own body", prop_in_body="the held item goes %s cm into the body", prop_gap="%s does not touch %s: gap %s cm"); part = lambda p: {"L": "left ", "R": "right "}.get(p[-1], "") * ("_" in p) + dict(fore="forearm", upper="upper arm", clav="collarbone", spine="torso").get(p.split("_")[0], p.split("_")[0])
    F = []
    for x in worst.values():
        v = val(x); t = {"self_clip": "%s goes %s cm into its own body" % (part(x["part"]), v), "limb_in_body": "%s goes %s cm into %s" % (part(x["part"]), v, x.get("into")), "prop_in_body": "the held item goes %s cm into the body" % v, "prop_gap": "%s does not touch %s: gap %s cm" % (part(x["part"]), x.get("into"), v)}.get(x["kind"], "%s %s: %s, limit %s" % (part(x["part"]), x["kind"].replace("_", " "), v, x.get("limit_deg", x.get("limit_cm"))))
        c = names[x["phase"]]; F.append(dict(clip=None if c == "rest" else c, frame=None if c == "rest" else x["frame"], look=True, text=t + (" (already at rest)" if c == "rest" else "")))
    sh = []
    for s in sorted(glob.glob(d + "/*.jpg")):
        mk = s[:-4] + ".marks.json"; o = s[:-4] + "_marked.jpg"
        if os.path.isfile(mk) and json.load(open(mk, encoding="utf-8")).get("marks"):
            r.go("color", [sys.executable, os.path.join(S, "annotate.py"), "draw", "--sheet", s, "--marks", mk, "--output", o])
        sh.append(o if os.path.isfile(o) else s)
    r.put("color", "LOOK" if F or len(pick) < len(C) else "PASS", "" if len(pick) == len(C) else "only the %d worst clips of %d are pictured (--full = all)" % (len(pick), len(C)), sh, F)
def hands(r):
    d = r.sub("hands"); I = r.info
    if not I["props"]: return r.put("hands", "NOT NEEDED", "nothing is held. Name the item with --prop if there is one")
    tool = first(T("fp_hand_studio", "fp_hand_audit_sheet.py"), os.path.join(os.environ.get("FPHS_STUDIO_DIR", ""), "fp_hand_audit_sheet.py"))
    if not tool: return r.put("hands", "NOT CHECKED", "FP Hand Studio is not on this computer. Set FPHS_STUDIO_DIR to its folder")
    F, sh, bad = [], [], []; jobs = [(h, f, p, s) for h in I["hold"] for f in h["frames"] for p, q in I["props"].items() for s in ("lr" if q == "b" else q if q in "lr" else "r")]
    def one(z):
        n, (h, f, p, s) = z; o = os.path.join(d, "grip_%02d_f%d_%s.png" % (n, f, s))
        r.go("hands", [sys.executable, tool, "--blend", h["file"], "--frame", str(f), "--side", s, "--prop", p, "--grip", r.a.grip, "--xray", "--out", o]); return h, f, p, s, o
    for h, f, p, s, o in map(one, enumerate(jobs)):
        w = "%s hand on %s" % ({"l": "left", "r": "right"}[s], p); j = json.load(open(o + ".json", encoding="utf-8")) if os.path.isfile(o + ".json") else {"result": "CHECK ERROR", "failures": ["no result, see hands/log.txt"]}
        sh.append(o); L = j["failures"] or ["the grip failed"]
        if j["result"] in ("CHECK ERROR", "NOT CHECKED"): bad.append("%s: %s" % (w, L[0][:140]))
        elif j["result"] != "PASS": F += [dict(clip=h["clip"], frame=f, text="%s: %s" % (w, t)) for t in L]
    r.put("hands", "FAIL" if F else "NOT CHECKED" if bad else "PASS", bad[0] if bad else "%d moments looked at" % len(jobs), sh, F)

# ---------------------------------------------------------------- one report
COL = {"PASS": "#4cc38a", "FAIL": "#ff6369", "LOOK": "#ffb224", "NOT CHECKED": "#c08cff", "NOT NEEDED": "#8b93a1"}
MEAN = {"PASS": "nothing found", "FAIL": "over a limit: fix it", "LOOK": "measured, but judge it by eye", "NOT CHECKED": "no answer, so not a pass", "NOT NEEDED": "nothing here to check"}
NUM = r"(-?\d+(?:\.\d+)?)"
def size(f):
    """amount, limit and how far over (1 = at the limit) from the sentence a tool wrote; None when it gave no number"""
    t = f["text"]; l = re.search(r"limit:? (?:of )?" + NUM + r"|[><] ?" + NUM, t); v = [float(x) for x in re.findall(r"(?<![\w.])" + NUM + r"(?= ?(?:%|°|deg|cm|mm))", t[:l.start()] if l else t)]
    v = v[-1] if v else None; l = float(l[1] or l[2]) if l else None; keeps = re.search(r"keeps " + NUM + "%", t)
    if keeps: v = float(keeps[1]); return v, l, 100 / max(v, 1)
    return v, l, (abs(v) / abs(l) if v is not None and l else 1 + abs(v) / 100 if v is not None else 1)
def failed(r, why):
    """the model could not be read: still leave a page that says so"""
    e = html.escape; page = os.path.join(r.out, "report.html"); json.dump(dict(version=VERSION, model=r.model, result="NOT CHECKED", why=why, checks={}, faults=[], report=page, seconds=round(time.time() - r.t0)), open(os.path.join(r.out, "summary.json"), "w", encoding="utf-8"), indent=1)
    open(page, "w", encoding="utf-8").write("<!doctype html><meta charset=utf-8><title>%s: anatomy check</title><body style=\"background:#14171c;color:#e8eaee;font:18px/1.5 'Segoe UI',sans-serif;padding:28px\"><h1>%s: NOT CHECKED</h1><p>Nothing was checked, because the model could not be read:</p><p>%s</p>" % (e(r.name), e(r.name), e(why)))
def finish(r):
    ks = [k for k in NAMES if k in r.res]; st = [r.res[k]["state"] for k in ks]; over = "FAIL" if "FAIL" in st else "NOT CHECKED" if "NOT CHECKED" in st else "LOOK" if "LOOK" in st else "PASS"
    rank = {k: i for i, k in enumerate(NAMES)}; 
    for f in r.faults: f["amount"], f["limit"], f["over"] = size(f)
    r.faults.sort(key=lambda f: (bool(f.get("look")), -f["over"], rank[f["check"]], str(f.get("clip") or ""), f.get("frame") or 0))      # over a limit first, worst on top
    one = {}                                                                                      # the same fault in several frames is one line
    for f in r.faults: one.setdefault((f["check"], f.get("clip"), re.sub(r"-?\d+(\.\d+)?", "#", f["text"]) if f.get("frame") is not None else f["text"]), []).append(f)
    r.faults = [dict(v[0], text=v[0]["text"] + (" (also at frame %s)" % ", ".join(str(x) for x in sorted({x["frame"] for x in v[1:]} - {v[0]["frame"]})[:12]) if len({x.get("frame") for x in v}) > 1 else "")) for v in one.values()]
    for k in ks: r.res[k]["count"] = sum(f["check"] == k for f in r.faults)
    for i, f in enumerate(r.faults, 1): f["n"] = i
    loose = [m for m in r.info["meshes"] if re.search(r"hair|fur|feather|cape|cloak|cloth|skirt|scarf|ribbon", m, re.I)]
    if loose: r.info["notes"] = r.info["notes"] + ["Loose hair, feathers or cloth: judge these by eye, the numbers mean little on them: " + ", ".join(loose)]
    left = [NAMES[k] for k in NAMES if k not in ks]; r.info["notes"] = r.info["notes"] + (["PARTIAL CHECK. Not run: " + ", ".join(left)] if left else [])
    S = dict(version=VERSION, model=r.model, result=over, checks=r.res, faults=r.faults, info=r.info, limits=r.rom, seconds=round(time.time() - r.t0), report=os.path.join(r.out, "report.html"), when=time.strftime("%Y-%m-%d %H:%M"))
    json.dump(S, open(os.path.join(r.out, "summary.json"), "w", encoding="utf-8"), indent=1); e = lambda x: html.escape(str(x)); chip = lambda s: '<b class=chip style="background:%s">%s</b>' % (COL[s], s)
    rows = "".join("<tr><td>%s<td><a href=#%s>%s</a><small>%s</small><td>%s" % (chip(r.res[k]["state"]), k, NAMES[k], WHY[k], e(r.res[k]["note"] or ("%d to fix" % r.res[k]["count"] if r.res[k]["count"] else MEAN[r.res[k]["state"]]))) for k in ks)
    g = lambda x: "" if x is None else "%g" % x
    fx = "".join("<tr><td>%d<td>%s<td>%s<td>%s<td>%s<td>%s<td>%s" % (f["n"], NAMES[f["check"]], e(f.get("clip") or "the model"), "" if f.get("frame") is None else f["frame"], e(f["text"]), g(f["amount"]), g(f["limit"])) for f in r.faults)
    pics = "".join('<h2 id=%s>%s %s</h2><p>%s</p>%s' % (k, NAMES[k], chip(r.res[k]["state"]), WHY[k], "".join('<figure><a href="%s"><img loading=lazy src="%s"></a><figcaption>%s</figcaption></figure>' % (p, p, e(os.path.splitext(os.path.basename(p))[0].replace("_", " "))) for p in r.res[k]["sheets"]) or "<p class=no>No pictures from this check.</p>") for k in ks)
    I = r.info; sub = "%s, %d bones, %s vertices, %d clips, items: %s" % (I["armature"], I["bones"], format(I["vertices"], ","), len(I["clips"]), ", ".join(I["props"]) or "none")
    open(S["report"], "w", encoding="utf-8").write("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>%s: anatomy check</title><style>
body{background:#14171c;color:#e8eaee;font:16px/1.5 'Segoe UI',system-ui,sans-serif;margin:0 auto;max-width:1500px;padding:28px}h1{margin:0;font-size:30px}h2{margin:44px 0 4px;font-size:22px}a{color:#9ecbff}p{color:#b4bac4;margin:4px 0 14px}
table{border-collapse:collapse;width:100%%;margin-top:14px}td,th{border-bottom:1px solid #2b303a;padding:9px 12px;text-align:left;vertical-align:top}th{color:#b4bac4;font-weight:600}small{display:block;color:#b4bac4;font-size:14px}.chip{color:#14171c;border-radius:4px;padding:2px 9px;font-size:13px;white-space:nowrap}
figure{margin:0 0 22px}img{max-width:100%%;border-radius:4px;background:#22262e}figcaption{color:#b4bac4;font-size:14px}.no{color:#8b93a1}.box{overflow-x:auto}</style>
<h1>%s %s</h1><p>%s<br>%s · %d s · limits %s · version %s</p>%s<table>%s</table><h2>Fix list (%d)</h2>%s%s""" % (e(r.name), e(r.name), chip(over), e(sub), S["when"], S["seconds"], r.rom, VERSION, "".join("<p>%s</p>" % e(n) for n in I["notes"] + I["lost"]), rows, len(r.faults),
        ("<div class=box><table><tr><th>#<th>Check<th>Clip<th>Frame<th>What is wrong<th>Amount<th>Limit%s</table></div>" % fx) if fx else "<p>Nothing measured. Still look at the pictures below: clawed fingers, an odd pose or a twisted grip only show to the eye.</p>", pics))
    return over, S["report"]
def remember(r, result):
    """tells the hooks (hooks/anatomy_hook.py) which files were checked, in which version, with which result"""
    home = os.environ.get("ANATOMY_CHECK_HOME") or os.path.join(os.path.expanduser("~"), ".anatomy_check"); p = os.path.join(home, "ledger.json")
    try:
        os.makedirs(home, exist_ok=True); L = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else dict(files={}, runs=[])
        for f in [r.model, *r.a.clips] if result != "NOT CHECKED" else []: L["files"][os.path.normcase(os.path.abspath(f))] = dict(mtime=r.seen[f], result=result, checks=r.a.want, report=os.path.join(r.out, "report.html"))
        L["runs"] = (L["runs"] + [dict(model=r.model, out=r.out, result=result, pictures=any(f.lower().endswith((".jpg", ".png")) for _, _, fs in os.walk(r.out) for f in fs), session=os.environ.get("CLAUDE_CODE_SESSION_ID", ""), t=time.time())])[-200:]
        t = "%s.%d" % (p, os.getpid()); json.dump(L, open(t, "w", encoding="utf-8"), indent=1); os.replace(t, p)
    except Exception as x: print("(the check list for the hooks was not updated: %s)" % x)
def main():
    a = args(); r = Run(a); os.makedirs(r.out, exist_ok=True)
    if LOCK and not a.no_queue and not os.environ.get("HEAVY_LOCK_HELD"): return subprocess.run([sys.executable, LOCK, "--game", r.game, "--", sys.executable, os.path.abspath(__file__), *sys.argv[1:]]).returncode
    r.seen = {f: os.path.getmtime(f) for f in [r.model, *a.clips]}
    for f in ("summary.json", "report.html", "info.json", "model.blend"):
        if os.path.isfile(os.path.join(r.out, f)): os.remove(os.path.join(r.out, f))                    # an old result never stands in for this run
    d = r.sub("prep"); job = os.path.join(d, "job.json"); json.dump(dict(model=r.model, clips=[os.path.abspath(c) for c in a.clips], out=r.out, props=a.prop, side=a.side, armature=a.armature, actions=[x.strip() for x in a.actions.split(",") if x.strip()], grips=9 if a.full else 3), open(job, "w"))
    rc, log = r.go("prep", r.bl(os.path.join(HERE, "prep_blender.py"), job))
    if "PREP-DONE" not in log: w = (re.findall(r"PREP-ERROR: (.+)", log) or [r.why(log)])[-1]; failed(r, w); print("NOT CHECKED: " + w); return 2
    r.info = json.load(open(os.path.join(r.out, "info.json"), encoding="utf-8")); print("%s: %s body, %d clips, items: %s" % (r.name, a.body, len(r.info["clips"]), ", ".join(r.info["props"]) or "none"), flush=True)
    want = a.want
    F = dict(range=lambda: joint(r, "model"), clips=lambda: joint(r, "clips"), twist=lambda: twist(r), rings=lambda: rings(r), flicker=lambda: flicker(r), color=lambda: color(r), hands=lambda: hands(r))
    def safe(k):
        s = time.time()
        try: F[k]()
        except Exception as x: r.put(k, "NOT CHECKED", "the check crashed: %r" % x)
        r.res[k]["seconds"] = round(time.time() - s)
    try: import psutil; free = psutil.virtual_memory().available / 2 ** 30
    except Exception: free = 0
    with ThreadPoolExecutor(2 if free > 12 else 1) as ex: list(ex.map(safe, [k for k in want if k not in ("color", "hands")]))      # colour sheets come last: they picture the frames the others found
    for k in ("color", "hands"):
        if k in want: safe(k)
    over, page = finish(r); remember(r, over); print("RESULT %s%s: %d to fix, %d s\nREPORT %s" % (over, "" if len(want) == len(NAMES) else " (partial: " + ", ".join(want) + ")", len(r.faults), time.time() - r.t0, page), flush=True)
    if a.open: os.startfile(page) if os.name == "nt" else subprocess.run(["open", page])
    return {"FAIL": 1, "LOOK": 1, "NOT CHECKED": 2, "PASS": 0}[over]
if __name__ == "__main__": sys.exit(main())
