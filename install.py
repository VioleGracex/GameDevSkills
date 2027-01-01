"""Install these skills for Claude Code, Antigravity and Gemini CLI.

    python install.py claude antigravity gemini --project D:/MyGame      this project only
    python install.py antigravity --global                               every project
    python install.py claude --project D:/MyGame --only human-anatomy combat-feel
    python install.py gemini --project D:/MyGame --groups game-dev unreal
    add --dry to see what would happen, --check to test what is installed

A skill is the same SKILL.md for all three programs. Only the folder differs, so paths inside the files are changed to match.
Run it again after a git pull: it updates what it installed itself. A skill you changed, or that was there before, is never touched.
"""
import argparse, hashlib, json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCAL = {"claude": ".claude/skills", "antigravity": ".agents/skills", "gemini": ".gemini/skills"}
GLOBAL = {"claude": "~/.claude/skills", "antigravity": "~/.gemini/config/skills", "gemini": "~/.gemini/skills"}
CLAUDE_ONLY = {"lane-coordinator", "workspace-authoring"}      # they steer the Claude app itself
LIST = ".gamedevskills.json"
TEXT = {".md", ".py", ".json", ".txt", ".ps1", ".sh", ".toml"}
SKIP = {"__pycache__", "hooks"}                                # hooks are for Claude; see README


def header(t):
    m = re.match(r"\ufeff?---\r?\n(.*?)\r?\n---[ \t]*(\r?\n|$)", t, re.S)
    n, d = [re.search(rf"^{k}:[ \t]*(\S.*)$", m.group(1), re.M) if m else None for k in ("name", "description")]
    return n.group(1).strip("\"' ") if n else "", d.group(1).strip() if d else ""


def files(src, who, folder):
    for f in sorted(src.rglob("*")):
        r = f.relative_to(src)
        if f.is_file() and not (SKIP if who != "claude" else {"__pycache__"}) & set(r.parts):
            b = f.read_bytes()
            if who != "claude" and f.suffix.lower() in TEXT:
                b = b.replace(b"~/.claude/skills", GLOBAL[who].encode()).replace(b".claude/skills", folder.encode())
            yield r, b


def digest(pairs):
    h = hashlib.sha256()
    for r, b in pairs: h.update(r.as_posix().encode() + b"\0" + b)
    return h.hexdigest()


def on_disk(d):
    return digest((f.relative_to(d), f.read_bytes()) for f in sorted(d.rglob("*")) if f.is_file() and "__pycache__" not in f.parts)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("who", nargs="+", choices=list(LOCAL)); a.add_argument("--project", type=Path); a.add_argument("--global", dest="glob", action="store_true")
    a.add_argument("--groups", nargs="+", default=["game-dev"], choices=["game-dev", "unreal", "unity", "blender"])
    a.add_argument("--only", nargs="+"); a.add_argument("--dry", action="store_true"); a.add_argument("--check", action="store_true")
    a = a.parse_args()
    if bool(a.project) == a.glob: sys.exit("Choose one: --project <folder> or --global")
    if a.project and not a.project.is_dir(): sys.exit(f"No such folder: {a.project}")
    every = {d.name: d for g in ("blender", "unity", "unreal", "game-dev") for d in (HERE/"skills"/g).iterdir() if (d/"SKILL.md").exists()}
    if a.only:
        if set(a.only) - set(every): sys.exit("Not in this repo: " + ", ".join(sorted(set(a.only) - set(every))))
        pick = {n: every[n] for n in a.only}
    else:       # a later group wins, so "--groups game-dev unity" gives the Unity version of a skill that has one
        pick = {d.name: d for g in a.groups for d in sorted((HERE/"skills"/g).iterdir()) if (d/"SKILL.md").exists()}
    bad = 0
    for who in a.who:
        root = Path(GLOBAL[who]).expanduser() if a.glob else a.project/LOCAL[who]
        folder = GLOBAL[who] if a.glob else LOCAL[who]
        book = root/LIST; mine = json.loads(book.read_text("utf-8")) if book.exists() else {}
        if a.check:
            for n, old in sorted(mine.items()):
                f = root/n/"SKILL.md"; name, desc = header(f.read_text("utf-8", "replace")) if f.exists() else ("", "")
                if not name or not desc: print(f"BROKEN {who}: {n}"); bad += 1
                elif on_disk(root/n) != old: print(f"changed by you {who}: {n}")
            print(f"{who}: {len(mine)} installed in {root}, {bad} broken"); continue
        new = same = 0; kept = []
        for n, src in pick.items():
            if who != "claude" and n in CLAUDE_ONLY: continue
            got = list(files(src, who, folder)); want = digest(got); d = root/n
            if d.exists() or d.is_symlink():
                now = on_disk(d)
                if now == want: same += 1; mine[n] = want; continue
                if mine.get(n) != now: kept.append(n); continue
            new += 1
            if a.dry: continue
            if d.exists(): shutil.rmtree(d)         # only reached for a folder this script made and nobody changed
            for r, b in got:
                (d/r).parent.mkdir(parents=True, exist_ok=True); (d/r).write_bytes(b)
            mine[n] = want
        if not a.dry: root.mkdir(parents=True, exist_ok=True); book.write_text(json.dumps(mine, indent=1, sort_keys=True), "utf-8")
        print(f"{who}: {new} {'to write' if a.dry else 'written'}, {same} already right, {len(kept)} left alone in {root}")
        if kept: print("   yours, not touched:", ", ".join(kept))
    if a.project and not a.check and not a.dry:
        n = 0
        for f in sorted((HERE/"_reference").rglob("*.md")):
            d = a.project/f.relative_to(HERE)
            if not d.exists(): d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, d); n += 1
        print(f"_reference: {n} rule files added, existing ones kept")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
