"""Copy the newest game development skills from this PC into this repo.

    python sync.py          copy, scan, rebuild the list in README.md
Then: git add -A && git commit -m "..." && git push
Stops with an error when a password, key or token is found.
Skills and _reference files that only another PC pushed are kept, and so is a _reference file whose last commit is newer than this PC's copy.
"""
import re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
U, H, N = Path("D:/UnrealProjects/.claude/skills"), Path.home()/".claude/skills", Path("D:/UnityProjects/.claude/skills")
SHORT = Path("D:/UnrealProjects/_tools/skill_finder/short.txt")
REF = Path("D:/UnrealProjects/_reference")
FOLDER = {"Characters": "game-dev", "Levels": "game-dev", "Checking": "game-dev", "Running the work": "game-dev", "Game pages": "game-dev",
          "Pictures and concept art": "game-dev", "2D art and UI": "game-dev", "Game design and building": "game-dev",
          "Unreal: look and assets": "unreal", "Unreal: tools": "unreal", "Unreal: C++": "unreal", "Unity": "unity", "Blender": "blender"}
SKIP = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "node_modules", ".env*", "*.blend1", "*.log", "*backup*",
                              ".github", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "SECURITY.md")
SECRET = re.compile(r"ghp_\w{20,}|github_pat_\w{20,}|(?<![\w-])sk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}|AIza[\w-]{30,}|AKIA[A-Z0-9]{16}|xox[bap]-[\w-]{10,}|hf_[A-Za-z]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY")
# This repo is public. Game names, accounts and other private words are listed in a file that stays on the PC, never here.
WORDS = Path("D:/UnrealProjects/_tools/skill_finder/private_words.txt")
TEXT = {".md", ".txt", ".py", ".js", ".mjs", ".ts", ".json", ".yml", ".yaml", ".sh", ".ps1", ".html", ".css", ".cs", ".cpp", ".h", ".toml", ".ini", ".bat"}

# Not needed to use the skills: a skill's own advertising pictures, old backups, one-time notes, and lists about this PC or its games.
DROP = {"codixel": ("images", "README.md"),
        "combat-feel": ("Visual_Prompt_Guide_v5.pdf",), "game-ui-craft": ("Game_UI_Guide.pdf",), "game-clothes": ("Game_Clothes_Guide.pdf",)}     # guides with pictures from unreleased games
DROP_REF = re.compile(r"_backup_|_PATCH\.md$|^(ACCEPTED_GAMES|GAMES_LEDGER|DISPOSAL|UE-Games_COMPARISON|REVIEW_STOPS|WIN_AND_LOSE_ON_TAPE|RECORDING|V1_FAULT_STATS)")
GONE = re.compile(r"^Archived \d+ \w+ \d+: ")

EXTRA = [(Path("D:/UnrealProjects/_tools/zfight/zfight_check.py"), "game-dev/anatomy-check/scripts/tools/zfight_check.py"),
         *[(Path("D:/UnrealProjects/_shared/ReachGuard")/f, f"game-dev/combat-feel/kit/{f}") for f in ("PFXReachGuard.h", "PFXReachGuard.cpp", "README.md")],
         (Path("D:/UnrealProjects/_tools/clip_room.py"), "game-dev/combat-feel/kit/clip_room.py")]

def words():
    """(pattern, text) for every private word; also finds 'NightLoom' written as 'Night Loom'."""
    out = []
    for l in WORDS.read_text("utf-8").splitlines():
        if not l.strip() or l.startswith("#"): continue
        w, _, to = l.partition(" => "); w = w.strip()
        if to: out.append((re.compile(re.escape(w)), to)); continue
        parts = re.findall(r"[A-Z]?[a-z']+|[A-Z]+(?![a-z])|\d+|&", w)
        out.append((re.compile(r"(?<![A-Za-z])" + r"[ _]?".join(map(re.escape, parts)) + r"(?![a-z])"), "ExampleGame"))
    return sorted(out, key=lambda x: -len(x[0].pattern))

def main():
    if not WORDS.exists(): sys.exit(f"Missing {WORDS}: without it private names would end up in this public repo. Nothing was changed.")
    private = words()
    out = HERE/"skills"
    names = {l.split("|")[0].strip() for l in SHORT.read_text("utf-8").splitlines() if "|" in l and not l.startswith("#")}
    have = {s.name for r in (U, H, N) if r.exists() for s in r.iterdir()} | names
    told = dict(re.findall(r"^\| \[([^\]]+)\]\([^)]*\) \| (.*) \|$", (HERE/"README.md").read_text("utf-8"), re.M))
    kept = [s for s in out.glob("*/*") if s.is_dir() and s.name not in have]          # pushed from another PC
    for s in out.glob("*/*"):
        if s not in kept: shutil.rmtree(s) if s.is_dir() else s.unlink()
    rows, missing = [], []
    for l in SHORT.read_text("utf-8").splitlines():
        if not l.strip() or l.startswith("#"): continue
        n, g, d = [x.strip() for x in l.split("|", 2)]
        if g not in FOLDER: continue
        src = next((r/n for r in (U, H, N, Path("D:/UnityProjects/.agents/skills")) if (r/n/"SKILL.md").exists()), None)
        if not src: missing.append(n); continue
        shutil.copytree(src, out/FOLDER[g]/n, ignore=SKIP)
        for x in DROP.get(n, ()):
            x = out/FOLDER[g]/n/x; shutil.rmtree(x) if x.is_dir() else x.unlink(missing_ok=True)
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
    (out/"game-dev/horror-game-design/horror_chapter.pdf").unlink(missing_ok=True)
    for s in kept: rows.append((s.parent.name, "", s.name, told.get(s.name, ""))); print("kept, only in the repo:", s.name)
    ref = HERE/"_reference"
    (ref/"rules").mkdir(parents=True, exist_ok=True)
    for f in [*REF.glob("*.md"), *(REF/"rules").glob("*.md")]:
        d = ref/f.relative_to(REF)
        if DROP_REF.search(f.name) or GONE.match(f.read_text("utf-8", "ignore")): d.unlink(missing_ok=True); continue
        if d.exists() and d.read_bytes() != f.read_bytes():
            when = subprocess.run(["git", "log", "-1", "--format=%ct", "--", str(d)], cwd=HERE, capture_output=True, text=True).stdout.strip()
            if when and int(when) > f.stat().st_mtime: print("kept, newer in the repo:", d.name); continue
        shutil.copy2(f, d)
    quick = [re.sub(r"[ _]", "", w) for w in (l.partition(" => ")[0].strip() for l in WORDS.read_text("utf-8").splitlines()) if w and w[0] != "#"]
    def clean(t):
        s = t.replace(" ", "").replace("_", "")                  # plain search first: most files have none
        if any(w in s for w in quick):
            for rx, to in private: t = rx.sub(lambda m: to, t)
        return t
    r = ["# Game development skills", "", "Skills for making games with Unreal, Unity and Blender. They work in Claude Code, Antigravity and Gemini CLI.", "",
         "Some skills are by other authors: a `LICENSE` file or an author named inside a skill is theirs, and their terms apply.", "",
         "## Install", "```", "python install.py claude antigravity gemini --project D:/MyGame", "```",
         "Name only the programs you use. Add `--groups game-dev unreal` (or `unity`, `blender`) for engine skills, `--only <skill> <skill>` for a few, `--global` instead of `--project` for every project. Fewer skills work better: each program has limited room for the list.", "",
         "| Program | In a project | For every project |", "|---|---|---|",
         "| Claude Code | `.claude/skills/` | `~/.claude/skills/` |", "| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |", "| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |", "",
         "A skill you changed yourself is never overwritten. `--check` tests what is installed. The reminder hooks (`hooks/` in some skills) are for Claude Code only.", "",
         "Skills that run a script in `_tools/` or `_shared/` still need those folders from the games PC.", "", "## Update", "Run `python sync.py`, then commit and push.", ""]
    for fo in ("game-dev", "unreal", "unity", "blender"):
        rs = [x for x in rows if x[0] == fo]; r += [f"## {fo} ({len(rs)})", "", "| Skill | What it does |", "|---|---|"] + [f"| [{n}](skills/{fo}/{n}/SKILL.md) | {d.replace('|', '/')} |" for _, _, n, d in rs] + [""]
    (HERE/"README.md").write_text("\n".join(r), "utf-8")
    # last step: private words out of every file and file name, then look again and stop on anything left
    bad = 0
    for f in [HERE/"README.md", *out.rglob("*"), *ref.rglob("*")]:
        if not f.is_file(): continue
        if f.suffix.lower() in TEXT or not f.suffix:
            b = f.read_bytes(); t = b.decode("utf-8", "surrogateescape"); c = clean(t)
            if c != t: f.write_bytes(c.encode("utf-8", "surrogateescape"))
            for m in SECRET.finditer(c): print("SECRET?", f.relative_to(HERE), m.group()[:8]+"..."); bad += 1
            if clean(c) != c: print("PRIVATE WORD LEFT:", f.relative_to(HERE)); bad += 1
        if clean(f.name) != f.name: f.replace(f.with_name(clean(f.name)))
    print(len(rows), "skills; not found:", missing, "; problems:", bad); return 1 if bad else 0
sys.exit(main())
