"""ROM + anatomy check CLI (global skill copy). Runs the Blender checkers headless and writes results to files.

  uv run rom_check.py model  <rig.fbx|.glb|.blend> --out <folder> --body human|arms [--joints spec.json]
  uv run rom_check.py clips  <rig.fbx> <clip.fbx> [...] --out <folder> --body human|arms [--rest <skinned rig.fbx>]
  uv run rom_check.py twist  <clip.fbx|.blend> [...] --out <folder> [--rest <skinned rig.fbx>]
  uv run rom_check.py volume <rig.fbx> --out <folder>
  uv run rom_check.py sync   [--from D:/UnrealProjects]     # pull newer checker/limits from the master repo

Exit 0 = pass, 1 = faults found, 2 = could not judge. Every run writes <out>/summary.json.
Blender: BLENDER_EXE env var, PATH, or common install folders.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent


def find_blender():
    c = [os.environ.get("BLENDER_EXE", ""), shutil.which("blender") or "",
         "D:/steam/steamapps/common/Blender/blender.exe",
         "C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe",
         "/Applications/Blender.app/Contents/MacOS/Blender"]
    c += sorted((str(p) for p in Path("C:/Program Files/Blender Foundation").glob("*/blender.exe")), reverse=True)
    for p in c:
        if p and Path(p).exists():
            return p
    sys.exit("Blender not found. Install it, or set BLENDER_EXE to the full path of blender.exe.")


def blender(script, args, out, env_extra=None):
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, **(env_extra or {}))
    cmd = [find_blender(), "-b", "--factory-startup", "-P", str(HERE / script), "--"] + [str(a) for a in args]
    log = out / (Path(script).stem + ".log")
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env=env)
    return p.returncode, log


def finish(out, kind, ok, fails, extra=None):
    s = {"check": kind, "ok": ok, "fail_count": len(fails), "fails": fails[:200]}
    s.update(extra or {})
    json.dump(s, open(out / "summary.json", "w", encoding="utf-8"), indent=2)
    print(("PASS" if ok else "FAIL (%d faults)" % len(fails)) + f" - {kind}. Written to: {out / 'summary.json'}")
    sys.exit(0 if ok else 1)


def joint(a, mode):
    out = Path(a.out).resolve()
    args = [mode, Path(a.rig).resolve(), out, "--body", a.body]
    if mode == "model" and a.joints:
        args += ["--joints", Path(a.joints).resolve()]
    if mode == "clips":
        args += [Path(c).resolve() for c in a.clips]
    env = {"CLIP_REST": str(Path(a.rest).resolve())} if getattr(a, "rest", None) else None
    _, log = blender("joint_check.py", args, out, env)
    rj = out / "result.json"
    if not rj.exists():
        print(f"Could not judge: no result.json. See log: {log}"); sys.exit(2)
    r = json.load(open(rj, encoding="utf-8"))
    finish(out, mode, r["ok"], r["fails"], {"sheets": r.get("sheets", []), "info": r.get("info", [])[:50], "log": str(log)})


def twist(a):
    out = Path(a.out).resolve()
    args = (["--rest", Path(a.rest).resolve()] if a.rest else []) + [Path(c).resolve() for c in a.clips]
    code, log = blender("twist_check.py", args, out)
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    fails = [l for l in lines if l.startswith("TWIST-FAIL ") and not l.startswith("TWIST-FAIL total")][:200]
    if code == 2 or any("TWIST-UNKNOWN" in l for l in lines):
        print(f"Could not judge (animation-only FBX needs --rest). Log: {log}"); sys.exit(2)
    finish(out, "twist", code == 0, fails, {"log": str(log)})


def volume(a):
    out = Path(a.out).resolve()
    _, log = blender("volume_check.py", [Path(a.rig).resolve(), out], out)
    print(f"Volume report (info only) written to: {out / 'volume.json'}  log: {log}")


def sync(a):
    src = Path(a.src)
    pairs = [("_tools/anatomy_gate/joint_check.py", "scripts/joint_check.py"),
             ("_tools/anatomy_gate/volume_check.py", "scripts/volume_check.py"),
             ("_tools/twist_check.py", "scripts/twist_check.py"),
             ("_shared/JointROM/joint_rom.json", "scripts/_shared/JointROM/joint_rom.json"),
             ("_shared/JointROM/joint_rom.py", "scripts/_shared/JointROM/joint_rom.py"),
             ("_shared/JointROM/body_rom.py", "scripts/_shared/JointROM/body_rom.py"),
             ("_reference/JOINT_LIMITS.md", "references/JOINT_LIMITS.md"),
             ("_reference/ANATOMY_MISTAKES.md", "references/ANATOMY_MISTAKES.md"),
             (".claude/skills/human-anatomy/SKILL.md", "references/human_anatomy_checks.md")]
    done = []
    for s, d in pairs:
        if (src / s).exists():
            shutil.copy2(src / s, SKILL / d); done.append(d)
    jc = SKILL / "scripts/joint_check.py"
    t = jc.read_text(encoding="utf-8")
    t = t.replace("ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))",
                  "ROOT = os.path.dirname(os.path.abspath(__file__))  # skill copy: data in scripts/_shared")
    jc.write_text(t, encoding="utf-8")
    print(f"Synced {len(done)} files from {src}")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = p.add_subparsers(dest="cmd", required=True)
m = sp.add_parser("model"); m.add_argument("rig"); m.add_argument("--out", required=True)
m.add_argument("--body", required=True, choices=["human", "arms"]); m.add_argument("--joints")
c = sp.add_parser("clips"); c.add_argument("rig"); c.add_argument("clips", nargs="+"); c.add_argument("--out", required=True)
c.add_argument("--body", required=True, choices=["human", "arms"]); c.add_argument("--rest")
t = sp.add_parser("twist"); t.add_argument("clips", nargs="+"); t.add_argument("--out", required=True); t.add_argument("--rest")
v = sp.add_parser("volume"); v.add_argument("rig"); v.add_argument("--out", required=True)
s = sp.add_parser("sync"); s.add_argument("--from", dest="src", default="D:/UnrealProjects")
a = p.parse_args()
{"model": lambda: joint(a, "model"), "clips": lambda: joint(a, "clips"), "twist": lambda: twist(a),
 "volume": lambda: volume(a), "sync": lambda: sync(a)}[a.cmd]()
