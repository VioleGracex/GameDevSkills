"""Reminder hook for three kinds of work: machines and buildings, game UI, helpers and upgrades.

.claude/settings.json:
  UserPromptSubmit          python "$CLAUDE_PROJECT_DIR/.claude/skills/machines-and-buildings/hooks/build_hook.py" prompt
  PreToolUse (Edit|Write)   python "$CLAUDE_PROJECT_DIR/.claude/skills/machines-and-buildings/hooks/build_hook.py" pre
Each reminder comes in full once per session, then as one line. It never blocks anything.
Test: python build_hook.py test
"""
import hashlib, json, re, sys, tempfile, time
from pathlib import Path

I = re.I
TOPICS = {
    "build": {
        "ask": re.compile(r"\b(robots?|mechs?|machines?|machinery|mechanical|pistons?|hydraulic\w*|gears?|cogs?|excavators?|cranes?|turrets?|tank tracks?|conveyors?|"
                          r"stairs?|staircases?|stairways?|buildings?|houses?|walls? (?:corner|mesh|join\w*)|roofs?|window frames?|door frames?|modular (?:kit|wall|piece)s?)\b", I),
        "code": re.compile(r"\b\w*(?:Piston|Hydraulic|Gear|Turret|Excavator|Staircase|Stairs|Robot|Mech|WheelTurn|make_wall|make_roof|make_stairs?)\w*\b"),
        "ext": (".cpp", ".h", ".py"),
        "full": "Machines and buildings rule: load the `machines-and-buildings` skill before modelling, rigging, moving or judging a robot, machine, building or stairs. "
                "(1) Metal does not bend: one bone per hard part, on the pin's centre, and each part touches its neighbour in every pose; prove it with machine_check.py. "
                "(2) At each join one part runs on and the other stops, never two faces in one plane; a flight of stairs is one mesh.",
        "short": "Machines and buildings: keep to the `machines-and-buildings` skill (load it if it is not in this conversation)."},
    "ui": {
        "ask": re.compile(r"\b(ui|hud|umg|widgets?|menus?|buttons?|tooltips?|icons?|(?:pause|title|shop|upgrade|inventory|settings|end) screens?|margins?|padding|readouts?|health ?bars?)\b", I),
        "code": re.compile(r"\b(?:SNew|SAssignNew|SHorizontalBox|SVerticalBox|UUserWidget|UTextBlock|UButton|DrawText|DrawHUD|FMargin|FSlateFontInfo)\b"),
        "ext": (".cpp", ".h", ".cs", ".uss", ".uxml"),
        "full": "UI rule: read _reference/rules/UI_BASICS.md and UI_RULES.md and load `game-ui-craft` before UI work. Players don't read: every action, item, goal, upgrade and warning "
                "has a picture with one or two words, and the screen works with its text hidden. Distances only 8, 16, 24, 32, 48, 64; card padding 24; 64 from the screen edge; "
                "nothing under 28 px; theme from the game's own world.",
        "short": "UI work: picture first with one or two words, steps of 8, text 28 px or more, theme from the game's world (UI_RULES.md)."},
    "help": {
        "ask": re.compile(r"\b(helpers?|minions?|companions?|drones?|robots?|workers?|automat(?:e|es|ion|ed)|incremental|idle game|clicker|upgrade tree|player upgrades?|upgrades?|auto-?collect\w*)\b", I),
        "code": re.compile(r"\b\w*(?:Helper|Minion|Drone|Worker|Upgrade|AutoCollect|IdleIncome)(?:Rate|Cost|Speed|Level|Income|Power|Count|s)?\b"),
        "ext": (".cpp", ".h", ".cs"),
        "full": "Helpers rule: read _reference/rules/HELPERS_AND_UPGRADES.md before designing or balancing helpers, robots, workers or upgrades. They take the boring part and never replace the player: "
                "the player's own upgrades grow as fast, and playing always earns at least twice what waiting does.",
        "short": "Helpers and upgrades: the player stays worth playing (HELPERS_AND_UPGRADES.md)."},
}
NOT_GAME = re.compile(r"\b(ui iteration hub|ui hub|github desktop|video clip|skills? page)\b", I)


def topics(text):
    text = re.sub(r"<(system-reminder|side-sessions-event|task-notification)>.*?</\1>", " ", text, flags=re.S)      # app notes, not the person
    text = NOT_GAME.sub(" ", text)
    return [k for k, t in TOPICS.items() if t["ask"].search(text)]


def first(session, kind):
    d = Path(tempfile.gettempdir()) / "build_rules_hook"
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
        cases = [("the robot arm looks disconnected", ["build", "help"]), ("make the stairs one mesh", ["build"]), ("excavator piston floats", ["build"]),
                 ("house walls flicker", ["build"]), ("fix the shop menu", ["ui"]), ("margins on the pause screen", ["ui"]), ("player upgrades feel weak", ["help"]),
                 ("add drones that collect trash", ["help"]), ("fix the spear grip", []), ("build the game", []), ("update the wiki", []),
                 ("zip the ui iteration hub", []), ("the walk clip slides", []), ("commit and push", [])]
        bad = [(t, topics(t), w) for t, w in cases if topics(t) != w]
        print("OK" if not bad else f"WRONG: {bad}")
        return bool(bad)
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except ValueError:
        return 0
    sid = data.get("session_id", "")
    if mode == "pre":
        ti = data.get("tool_input") or {}
        ext = Path(str(ti.get("file_path", ""))).suffix.lower()
        body = str(ti.get("new_string") or ti.get("content") or "")
        hit = [k for k, t in TOPICS.items() if ext in t["ext"] and len(set(t["code"].findall(body))) >= 2]
        out = [TOPICS[k]["full"] for k in hit if first(sid, k)]
        event = "PreToolUse"
    else:
        out = [TOPICS[k]["full"] if first(sid, k) else TOPICS[k]["short"] for k in topics(str(data.get("prompt") or ""))]
        event = "UserPromptSubmit"
    if out:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": "\n".join(out)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
