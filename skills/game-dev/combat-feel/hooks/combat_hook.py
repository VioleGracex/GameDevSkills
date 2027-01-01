"""Combat reminder hook. Loads the combat-feel skill when the work is about fighting, weapons or combat animation.

.claude/settings.json:
  UserPromptSubmit          python "$CLAUDE_PROJECT_DIR/.claude/skills/combat-feel/hooks/combat_hook.py" prompt
  PreToolUse (Edit|Write)   python "$CLAUDE_PROJECT_DIR/.claude/skills/combat-feel/hooks/combat_hook.py" pre
The full reminder comes once per session, a one-line one after that. It never blocks anything.
Test: python combat_hook.py test
"""
import hashlib, json, re, sys, tempfile, time
from pathlib import Path

STRONG = re.compile(r"\b(combat|fight\w*|melee|parr(?:y|ies|ied|ying)|dodg\w*|i-?frames?|hit ?box\w*|hurt ?box\w*|hit ?stop|combos?|lunge\w*|"
                    r"spears?|swords?|halberds?|katanas?|greatswords?|daggers?|axes|twin ?blades?|stagger\w*|poise|block(?:ing)? (?:attack|hit)s?|"
                    r"(?:sword|spear|weapon|heavy|light|jump|enemy|boss|melee) attacks?|attack (?:anim\w*|clips?|moves?|range|reach)|"
                    r"(?:dash|roll)(?:es|s|ing)? (?:goes |go )?(?:into|through|past|at|away)|(?:dodge|combat|dive) rolls?|souls ?-?like|weapons?.{0,40}(?:clip\w*|wall|reach))\b", re.I)
WEAK = re.compile(r"\b(attack\w*|weapons?|boss(?:es)?|enem(?:y|ies)|dash\w*|block\w*|swing\w*|slash\w*|stab\w*|strike\w*|clipp?ing)\b", re.I)
CODE = re.compile(r"\b\w*(?:Attack|Parry|Dodge|Dash|Lunge|HitStop|Melee|Combo|IFrame|WeaponTrace|SwingT)\w*\b")
FULL = ("Combat rule: this work touches fighting, weapons or combat animation. Load the `combat-feel` skill before writing or judging it. "
        "Two things it settles: (1) the player can read every attack and knows the answer (wind-up, one warning, parry or dodge window, a result that looks and sounds different); "
        "(2) nothing that reaches past the capsule clips: long weapons, stretched arms, jumps, lunges, dashes and rolls follow _reference/rules/WEAPON_CLIPPING.md, "
        "use the shared ReachGuard (third person) or FPHoldGuard (first person), and are proved in the running game with zero `weapon-clip`, `weapon-body` and `arm-clip` lines.")
SHORT = "Combat work: keep to the `combat-feel` skill and _reference/rules/WEAPON_CLIPPING.md (load them if they are not in this conversation)."


def wants(text):
    return bool(STRONG.search(text)) or len({m.group(1).lower() for m in WEAK.finditer(text)}) >= 2


def first(session, kind):
    d = Path(tempfile.gettempdir()) / "combat_feel_hook"
    try:
        d.mkdir(exist_ok=True)
        f = d / hashlib.sha1(f"{session}|{kind}".encode()).hexdigest()[:16]
        new = not f.exists()
        f.write_text(str(time.time()))
        return new
    except OSError:
        return True


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "prompt"
    if mode == "test":
        yes = ["fix the spear going into the wall", "make the boss attack slower", "add a parry", "the roll goes through enemies", "enemy dash clipping", "sword combo feels weak", "rolling into enemies clips", "dodge window"]
        no = ["update the wiki", "the button does not click", "fix the shop menu", "roll back the last commit", "ExampleGame map", "block the road with a fence", "zip the skills", "video clip too large"]
        bad = [t for t in yes if not wants(t)] + [t for t in no if wants(t)]
        print("OK" if not bad else f"WRONG: {bad}")
        return bool(bad)
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except ValueError:
        return 0
    sid = data.get("session_id", "")
    if mode == "pre":
        ti = data.get("tool_input") or {}
        if Path(str(ti.get("file_path", ""))).suffix.lower() not in (".cpp", ".h", ".cs"):
            return 0
        if len(set(CODE.findall(str(ti.get("new_string") or ti.get("content") or "")))) < 2 or not first(sid, "any"):
            return 0
        event, text = "PreToolUse", FULL
    else:
        if not wants(str(data.get("prompt") or "")):
            return 0
        event, text = "UserPromptSubmit", FULL if first(sid, "any") else SHORT
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
