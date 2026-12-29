"""Adds the anatomy hooks to a project's .claude/settings.json and keeps every hook already there.
python install_hooks.py <project folder> [--remove]"""
import json, os, shutil, sys
args = [a for a in sys.argv[1:] if a != "--remove"]
if len(args) != 1 or not os.path.isdir(args[0]): sys.exit(__doc__)
p = os.path.join(args[0], ".claude", "settings.json"); s = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
H = s.setdefault("hooks", {}); hook = os.path.join(os.path.dirname(os.path.abspath(__file__)), "anatomy_hook.py").replace("\\", "/")
root = os.path.abspath(args[0]).replace("\\", "/")
if hook.lower().startswith(root.lower() + "/"): hook = "$CLAUDE_PROJECT_DIR" + hook[len(root):]
for e in list(H):
    for m in H[e]: m["hooks"] = [h for h in m["hooks"] if "anatomy_hook.py" not in h.get("command", "")]
    H[e] = [m for m in H[e] if m["hooks"]]
    if not H[e]: del H[e]
if "--remove" not in sys.argv:
    py = "python" if os.name == "nt" else "python3"
    H.setdefault("PostToolUse", []).append({"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": '%s "%s" post' % (py, hook), "timeout": 20}]})
    H.setdefault("Stop", []).append({"hooks": [{"type": "command", "command": '%s "%s" stop' % (py, hook), "timeout": 30}]})
os.makedirs(os.path.dirname(p), exist_ok=True)
if os.path.isfile(p): shutil.copy2(p, p + ".before_anatomy")
json.dump(s, open(p, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False); print("removed" if "--remove" in sys.argv else "installed", p)
