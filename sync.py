"""Copy the newest game development skills from this PC into this repo.

    python sync.py          copy, scan, rebuild the list in README.md
Then: git add -A && git commit -m "..." && git push
Stops with an error when a password, key or token is found.
"""
import re, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
U, H, N = Path("D:/UnrealProjects/.claude/skills"), Path.home()/".claude/skills", Path("D:/UnityProjects/.claude/skills")
SHORT = Path("D:/UnrealProjects/_tools/skill_finder/short.txt")
REF = Path("D:/UnrealProjects/_reference")
FOLDER = {"Characters": "game-dev", "Levels": "game-dev", "Checking": "game-dev", "Running the work": "game-dev", "Game pages": "game-dev",
          "Pictures and concept art": "game-dev", "2D art and UI": "game-dev", "Game design and building": "game-dev",
          "Unreal: look and assets": "unreal", "Unreal: tools": "unreal", "Unreal: C++": "unreal", "Unity": "unity", "Blender": "blender"}
SKIP = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "node_modules", ".env*", "*.blend1", "*.log")
SECRET = re.compile(r"ghp_\w{20,}|github_pat_\w{20,}|(?<![\w-])sk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}|AIza[\w-]{30,}|AKIA[A-Z0-9]{16}|xox[bap]-[\w-]{10,}|hf_[A-Za-z]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY")
MAIL = re.compile(r"\b(?:ouiki|khaild)[\w.+-]*@[\w-]+\.com", re.I)     # the owner's own addresses only
TEXT = {".md", ".txt", ".py", ".js", ".mjs", ".ts", ".json", ".yml", ".yaml", ".sh", ".ps1", ".html", ".css", ".cs", ".cpp", ".h", ".toml", ".ini", ".bat"}

EXTRA = [(Path("D:/UnrealProjects/_tools/zfight/zfight_check.py"), "game-dev/anatomy-check/scripts/tools/zfight_check.py")]

def main():
    out = HERE/"skills"
    if out.exists(): shutil.rmtree(out)
    rows, missing = [], []
    for l in SHORT.read_text("utf-8").splitlines():
        if not l.strip() or l.startswith("#"): continue
        n, g, d = [x.strip() for x in l.split("|", 2)]
        if g not in FOLDER: continue
        src = next((r/n for r in (U, H, N, Path("D:/UnityProjects/.agents/skills")) if (r/n/"SKILL.md").exists()), None)
        if not src: missing.append(n); continue
        shutil.copytree(src, out/FOLDER[g]/n, ignore=SKIP)
        rows.append((FOLDER[g], g, n, d.removeprefix("HIDE").strip()))
    for a, b in EXTRA:                                  # shared tools a skill needs to work on another computer
        d = out/b; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(a, d)
    # Unity versions of skills that also exist for Unreal
    for s in sorted(N.iterdir()):
        if (s/"SKILL.md").exists() and not (out/"unity"/s.name).exists():
            if any(r[2] == s.name for r in rows) or s.name in ("plugin",):
                t = next((r for r in rows if r[2] == s.name), None)
                if t and (s/"SKILL.md").read_bytes() != (out/t[0]/s.name/"SKILL.md").read_bytes():
                    shutil.copytree(s, out/"unity"/s.name, ignore=SKIP); rows.append(("unity", "Unity versions", s.name, t[3]))
    ref = HERE/"_reference"
    if ref.exists(): shutil.rmtree(ref)
    (ref/"rules").mkdir(parents=True)
    for f in [*REF.glob("*.md"), *(REF/"rules").glob("*.md")]: shutil.copy2(f, ref/f.relative_to(REF))
    bad = 0
    for f in [*out.rglob("*"), *ref.rglob("*")]:
        if f.is_file() and f.suffix.lower() in TEXT:
            t = f.read_text("utf-8", "ignore")
            for m in SECRET.finditer(t): print("SECRET?", f.relative_to(HERE), m.group()[:8]+"..."); bad += 1
            if MAIL.search(t): f.write_text(MAIL.sub("you@example.com", t), "utf-8", newline=""); print("mail removed:", f.relative_to(HERE))
    r = ["# Game development skills", "", "Claude Code skills for making games with Unreal, Unity and Blender.", "",
         "**Keep this repo private.** Some skills are by other authors, and not all of them have a licence that allows sharing. A `LICENSE` file inside a skill belongs to its author.", "",
         "## Install", "Copy the skill folders you want into `.claude/skills/` in your project, or into `~/.claude/skills/` for every project. Copy `_reference/` into the project root: many skills read it.", "",
         "Skills that run a script in `_tools/` or `_shared/` still need those folders from the games PC.", "", "## Update", "Run `python sync.py`, then commit and push.", ""]
    for fo in ("game-dev", "unreal", "unity", "blender"):
        rs = [x for x in rows if x[0] == fo]; r += [f"## {fo} ({len(rs)})", "", "| Skill | What it does |", "|---|---|"] + [f"| [{n}](skills/{fo}/{n}/SKILL.md) | {d.replace('|', '/')} |" for _, _, n, d in rs] + [""]
    (HERE/"README.md").write_text("\n".join(r), "utf-8")
    print(len(rows), "skills; not found:", missing, "; secrets:", bad); return 1 if bad else 0
sys.exit(main())
