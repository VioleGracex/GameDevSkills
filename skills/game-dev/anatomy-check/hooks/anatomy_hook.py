"""Claude Code hooks for the anatomy check.

post  (PostToolUse on Bash|PowerShell): a rigged .fbx/.glb was just written -> says which check to run, once per file version.
stop  (Stop): blocks once when this session wrote a rigged model or clip that was never checked, or ran the check and opened none of its pictures.

Reads ~/.anatomy_check/ledger.json, which anatomy_check.py writes after every run. Never blocks twice for the same thing, and a fault in the
hook itself never stops work: it is written to ~/.anatomy_check/hook_errors.log. Install: python install_hooks.py <project folder>
"""
import json, os, re, sys, time, traceback
HOME = os.environ.get("ANATOMY_CHECK_HOME") or os.path.join(os.path.expanduser("~"), ".anatomy_check")
CHECK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "anatomy_check.py").replace("\\", "/")
PATH = re.compile(r"""(?:[A-Za-z]:|~|\.{1,2})?[\\/]*[^\s"'`<>|*?:;,=()\[\]{}\\/]+(?:[\\/]+[^"'`<>|*?:;,=()\[\]{}\\/\r\n]+)*\.(?:fbx|glb)\b""", re.I)
SKIP = re.compile(r"[\\/](_work[^\\/]*|_out[^\\/]*|_downloads|_library|_backups|UnrealArchive|Temp|tmp|node_modules|Intermediate|Saved)[\\/]", re.I)
load = lambda p, d: json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else d
key = lambda p: os.path.normcase(os.path.abspath(p))
def save(p, d):
    os.makedirs(HOME, exist_ok=True); t = "%s.%d" % (p, os.getpid()); json.dump(d, open(t, "w", encoding="utf-8"), indent=1); os.replace(t, p)
def rigged(p):
    """has a skeleton, so it is a character or a clip and not a plain prop"""
    if os.path.getsize(p) > 400e6: return False
    b = open(p, "rb").read()
    return b"LimbNode" in b if p.lower().endswith(".fbx") else b'"skins"' in b[:4000000]
def files(text, cwd):
    out = {}
    for m in PATH.findall(text):
        m = re.sub(r"[\\/]+", "/", m.strip()); m = re.sub(r"^/([a-zA-Z])/", r"\1:/", m) if os.name == "nt" else m
        for t in {m, m.split(" ")[-1]}:                                                    # "copy a.fbx b.fbx" arrives as one piece
            p = os.path.abspath(os.path.join(cwd, os.path.expanduser(t)))
            if os.path.isfile(p) and not SKIP.search(p): out[key(p)] = p
    return list(out.values())
def unchecked(ps, since):
    led = load(os.path.join(HOME, "ledger.json"), {}).get("files", {})
    return [p for p in ps if os.path.getmtime(p) >= since and led.get(key(p), {}).get("mtime", 0) < os.path.getmtime(p) - 1 and rigged(p)]
def command(ps): return 'python "%s" "%s"' % (CHECK, ps[0].replace("\\", "/")) + "".join(' "%s"' % p.replace("\\", "/") for p in ps[1:4])
class Told:
    """what was already said, so nothing is said twice"""
    def __init__(s): s.p = os.path.join(HOME, "told.json"); s.d = {k: v for k, v in load(s.p, {}).items() if time.time() - v < 14 * 86400}
    def new(s, k): n = k not in s.d; s.d[k] = time.time(); return n
    def save(s): save(s.p, s.d)
def post(d):
    text = json.dumps(d.get("tool_input", {})) + "\n" + json.dumps(d.get("tool_response", ""))
    if not re.search(r"\.(fbx|glb)", text, re.I) or "anatomy_check.py" in text: return
    told = Told(); ps = [p for p in unchecked(files(text.replace("\\\\", "/").replace("\\n", "\n").replace('\\"', '"'), d.get("cwd") or os.getcwd()), time.time() - 900) if told.new("post|%s|%d" % (key(p), os.path.getmtime(p)))]; told.save()
    if ps: return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "ANATOMY CHECK: new rigged file, not checked yet: %s. Before using it, run (character first, then its clips): %s\nA quick part first: add --only clips,twist." % (", ".join(os.path.basename(p) for p in ps[:6]), command(ps))}}
def session(d):
    """what this session asked its tools to do (new part of the transcript only)"""
    p = d.get("transcript_path") or ""
    if not os.path.isfile(p): return
    sf = os.path.join(HOME, "sessions.json"); S = {k: v for k, v in load(sf, {}).items() if time.time() - v["t"] < 14 * 86400}; sid = d.get("session_id") or p
    s = S.setdefault(sid, dict(at=max(0, os.path.getsize(p) - 20000000), since=time.time() - 6 * 3600, files=[], read=[], t=0)); cwd = d.get("cwd") or os.getcwd()
    with open(p, "rb") as f:
        f.seek(s["at"]); new = f.read(); new = new[:new.rfind(b"\n") + 1]; s["at"] += len(new)
    for line in new.split(b"\n"):
        if b'"tool_use"' not in line: continue
        try: msg = json.loads(line).get("message", {}).get("content", [])
        except Exception: continue
        for c in msg if isinstance(msg, list) else []:
            if not isinstance(c, dict) or c.get("type") != "tool_use": continue
            i = c.get("input") or {}
            if c.get("name") == "Read" or "screenshot" in str(i.get("action")): s["read"].append(str(i.get("file_path") or "").replace("\\", "/").lower())
            else: s["files"] += files("\n".join(str(v) for v in i.values()), cwd)
    s["files"] = sorted(set(s["files"]))[-400:]; s["read"] = s["read"][-400:]; s["t"] = time.time(); save(sf, S); return s
def stop(d):
    s = session(d)
    if not s: return
    told = Told(); say = []; ps = [p for p in unchecked([p for p in s["files"] if os.path.isfile(p)], s["since"]) if told.new("stop|%s|%d" % (key(p), os.path.getmtime(p)))]
    if ps: say.append("these characters or clips changed and were never checked: %s. Run (character first, then its clips): %s" % (", ".join(os.path.basename(p) for p in ps[:8]), command(ps)))
    for r in load(os.path.join(HOME, "ledger.json"), {}).get("runs", []):
        out = r["out"].replace("\\", "/").lower()
        if r.get("session") and r["session"] == d.get("session_id") and r["pictures"] and r["result"] != "NOT CHECKED" and not any(x.startswith(out) and x.endswith((".jpg", ".png")) for x in s["read"]) and told.new("look|%s|%d" % (out, r["t"])):
            say.append("the check of %s says %s, but none of its pictures was opened. Look at them at full size (%s) before calling the model good" % (os.path.basename(r["model"]), r["result"], r["out"]))
    told.save()
    if say and not d.get("stop_hook_active"): return {"decision": "block", "reason": "ANATOMY CHECK: before ending:\n- " + "\n- ".join(say) + "\nIf it cannot run now, say in the final message which file is not checked and why. This is said once per file version."}
    if say: return {"systemMessage": "Anatomy check still open: " + " | ".join(say)}
if __name__ == "__main__":
    try:
        r = {"post": post, "stop": stop}[sys.argv[1]](json.loads(sys.stdin.buffer.read().decode("utf-8")))
        if r: print(json.dumps(r))
    except Exception:
        os.makedirs(HOME, exist_ok=True); open(os.path.join(HOME, "hook_errors.log"), "a", encoding="utf-8").write(time.strftime("%F %T ") + traceback.format_exc() + "\n")
