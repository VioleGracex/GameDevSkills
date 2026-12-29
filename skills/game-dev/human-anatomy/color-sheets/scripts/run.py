"""run.py - launch colorsheet.py in background Blender (finds Blender, hides the console, keeps a log).

  python run.py render  --config job.json [--blender PATH] [--prefix "wrapper command"]
  python run.py inspect --config job.json        (rig map only: check left/right and segments on a new rig)

Blender lookup order: --blender, $BLENDER, PATH, common install folders (Windows/macOS/Linux, Steam).
--prefix: optional command placed in front of the Blender call (a job queue, nice, a lock tool), split like a shell line.
"""
import argparse, os, shutil, subprocess, sys, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
def find_blender(arg):
    for c in [arg, os.environ.get("BLENDER"), shutil.which("blender")]:
        if c and os.path.isfile(c): return c
    pats = [r"C:\Program Files\Blender Foundation\Blender*\blender.exe", r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
            r"D:\steam\steamapps\common\Blender\blender.exe", "/Applications/Blender.app/Contents/MacOS/Blender", "/usr/bin/blender", "/snap/bin/blender"]
    for p in pats:
        hits = sorted(glob.glob(p))
        if hits: return hits[-1]
    sys.exit("ERROR: Blender not found; pass --blender or set BLENDER")
p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["render", "inspect"]); p.add_argument("--config", required=True)
p.add_argument("--blender"); p.add_argument("--prefix"); a = p.parse_args()
cfg = json.load(open(a.config, encoding="utf-8"))
if any(ord(c) > 127 for c in cfg.get("out", "")): sys.exit("ERROR: 'out' must be ASCII-only: " + cfg["out"])
cmd = [find_blender(a.blender), "-b", "--factory-startup", "--python", os.path.join(HERE, "colorsheet.py"), "--", a.cmd, "--config", os.path.abspath(a.config)]
if a.prefix: import shlex; cmd = shlex.split(a.prefix, posix=os.name != "nt") + cmd
flags = 0x08000000 if os.name == "nt" else 0   # CREATE_NO_WINDOW
pr = subprocess.run(cmd, capture_output=True, text=True, errors="replace", creationflags=flags)
log = os.path.join(cfg["out"], "blender_%s.log" % a.cmd); os.makedirs(cfg["out"], exist_ok=True); open(log, "w", encoding="utf-8").write(pr.stdout + pr.stderr)
keep = [l for l in (pr.stdout + pr.stderr).splitlines() if l.startswith(("SHEET", "FINDINGS", "RIGMAP", "OUT", "ERROR")) or "Traceback" in l or "Error:" in l]
print("\n".join(keep[-40:])); print("Log: " + log)
sys.exit(0 if any(l.startswith("OUT") for l in keep) else 1)
