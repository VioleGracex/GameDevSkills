"""Verify an isolated Unity root marker round trip from recorded Pipeline MCP and CLI reads."""
import argparse
import json
import math
from pathlib import Path, PurePosixPath
import re
import runpy

# Load only our sibling, including under python -I. Never add the capture to sys.path.
session = runpy.run_path(str(Path(__file__).with_name("probe_session.py")))
STATUS = "editor_status console_status "
REOPEN = "scene_save scene_open scene_open"
PHASES = {
    "start": STATUS + "scene_open scene_list_open",
    "add": STATUS + "scene_list_open gameobject_find gameobject_create gameobject_find",
    "save": STATUS + "scene_list_open gameobject_find gameobject_set_transform " + REOPEN,
    "undo": STATUS + "scene_list_open gameobject_find gameobject_delete " + REOPEN
            + " gameobject_find scene_list_open console_status",
}
CLI = ("cli-found", "cli-transform")


class InvalidProof(ValueError):
    pass


def check(ok, reason):
    if not ok:
        raise InvalidProof(reason)


def decode(text):
    return json.loads(text, object_pairs_hook=session["unique_fields"])


def read(path, mcp):
    value = decode(path.read_text(encoding="utf-8-sig"))
    success = session["require_success"]
    success(value)
    if mcp:
        if "jsonrpc" in value:
            check(value["jsonrpc"] == "2.0", "RPC")
            value = value["result"]
            success(value)
        blocks = value["content"]
        check(type(blocks) is list and len(blocks) == 1 and blocks[0]["type"] == "text", "content")
        success(blocks[0])
        body = decode(blocks[0]["text"])
        if "structuredContent" in value:
            check(json.dumps(body, sort_keys=True, allow_nan=False) ==
                  json.dumps(value["structuredContent"], sort_keys=True, allow_nan=False), "conflict")
        value = body
    if isinstance(value, dict):
        success(value)
        check("data" not in value and "content" not in value, "expected raw result")
    return value


def one(rows):
    check(type(rows) is list and len(rows) == 1, "expected one result")
    session["require_success"](rows[0])
    return rows[0]


def check_editor(editor, args, dirty):
    session["require_success"](editor)
    key = session["project_key"]
    check(key(editor["projectPath"]) == key(args.project) and editor["unityVersion"] == args.version
          and editor["status"] == "ready" and editor["playMode"] == "stopped"
          and editor["compiling"] is False and editor["domainReloadInProgress"] is False
          and editor.get("compilationFailed", False) is False and editor["sceneDirty"] is dirty,
          "editor status")
    role, name, loads = editor["role"], editor["instanceName"], editor["codeLoadCount"]
    check(isinstance(role, str) and role.strip() and isinstance(name, str) and name.strip()
          and type(loads) is int and loads > 0, "editor identity")
    return role, name, loads


def check_console(console):
    truth = console["groundTruth"]
    age = truth["ageMs"]
    check(console["dropped"] is False and console["reset"] is False and truth["seeded"] is True
          and type(age) is int and 0 <= age <= session["MAX_SAMPLE_AGE_MS"]
          and truth["compilationFailed"] is False and truth["compiling"] is False
          and all(type(n) is int and n == 0 for n in (truth["consoleErrors"], console["counts"]["error"])),
          "console status")


def scene_asset(row):
    guid = row["guid"]
    path = row["assetPath"]
    check(isinstance(path, str) and path.startswith("Assets/") and path.endswith(".unity")
          and ".." not in PurePosixPath(path).parts, "scene path")
    check(row.get("hierarchyPath") is None and row.get("instanceId") is None
          and row["type"] == "SceneAsset" and re.fullmatch("[0-9a-f]{32}", guid) and int(guid, 16)
          and type(row["fileId"]) is int and row["fileId"] > 0
          and row["globalId"] == f"GlobalObjectId_V1-1-{guid}-{row['fileId']}-0", "scene identity")
    return path, guid, row["fileId"]


def local_id(row, kind, guid, marker):
    session["require_success"](row)
    match = re.fullmatch(f"GlobalObjectId_V1-2-{guid}-([1-9][0-9]*)-0", row["globalId"])
    check(match and row["type"] == kind and row["hierarchyPath"] == marker, "marker identity")
    check(all(row.get(field) is None for field in ("assetPath", "guid", "fileId"))
          and re.fullmatch("-?[1-9][0-9]*", row["instanceId"]), "scene object reference")
    return match[1]


def position(values, expected):
    check(type(values) is list and len(values) == 3 and any(values)
          and all(type(n) in (float, int) and math.isfinite(n) for n in values)
          and values == expected, "marker position")


def snapshots(args, game, transform, root_count):
    base = args.capture / PurePosixPath(args.scene).stem
    before, written, after = [base.with_name(base.name + "." + ext).read_bytes()
                              for ext in ("before", "written", "after")]
    check(before == after and before != written and before.startswith(b"%YAML"), "scene bytes")
    original, changed = [data.decode("utf-8").splitlines() for data in (before, written)]
    def count_names(lines):
        count = 0
        for line in lines:
            if not line.startswith("  m_Name:"):
                continue
            value = line.partition(":")[2].strip()
            if value.startswith('"'):
                value = decode(value)
            elif value.startswith("'"):
                check(value.endswith("'") and len(value) > 1, "quoted name")
                value = value[1:-1].replace("''", "'")
            else:
                value = value.partition(" #")[0].rstrip()
            count += value == args.marker[1:]
        return count

    check(count_names(original) == 0 and count_names(changed) == 1, "serialized marker count")

    # Restrict this proof to plain text scenes with an added root GameObject and its Transform.
    def take(kind, file_id, label):
        header = f"--- !u!{kind} &{file_id}"
        check(changed.count(header) == 1 and header not in original, "serialized identity")
        start = changed.index(header)
        end = next((i for i in range(start + 1, len(changed)) if changed[i].startswith("--- ")), len(changed))
        body = changed[start + 1:end]
        check(body and body[0] == label, "serialized type")
        del changed[start:end]
        return body

    obj = take(1, game, "GameObject:")
    tr = take(4, transform, "Transform:")

    def field(lines, key, expected):
        check([line for line in lines if line.startswith(key)] == [key + " " + expected],
              "serialized ownership")

    field(obj, "  m_Name:", args.marker[1:])
    check([line for line in obj if line.startswith("  m_Component:")] == ["  m_Component:"]
          and obj[obj.index("  m_Component:") + 1] == f"  - component: {{fileID: {transform}}}",
          "serialized component list")
    field(obj, "  - component:", f"{{fileID: {transform}}}")
    field(tr, "  m_GameObject:", f"{{fileID: {game}}}")
    field(tr, "  m_Father:", "{fileID: 0}")
    xyz = [line for line in tr if line.startswith("  m_LocalPosition:")]
    check(len(xyz) == 1, "serialized position count")
    match = re.fullmatch(r"  m_LocalPosition: \{x: ([^,]+), y: ([^,]+), z: ([^}]+)\}", xyz[0])
    check(match, "serialized position")
    position([float(v) for v in match.groups()], args.position)
    root = f"  - {{fileID: {transform}}}"
    check(changed.count("SceneRoots:") == 1, "scene roots container")
    container = changed.index("SceneRoots:")
    check(container > 0 and re.fullmatch(r"--- !u!1660057539 &[1-9][0-9]*", changed[container - 1]),
          "scene roots type")
    roots = changed.index("  m_Roots:") + 1
    check(roots > container + 1 and not any(line.startswith("--- ") for line in changed[container:roots])
          and sum(line.startswith("  m_Roots:") for line in changed) == 1, "scene roots list")
    entries = []
    for line in changed[roots:]:
        if not re.fullmatch(r"  - \{fileID: -?[0-9]+\}", line):
            break
        entries.append(line)
    check(len(entries) == root_count + 1 and entries.count(root) == 1, "scene root")
    del changed[roots + entries.index(root)]
    if root_count == 0:
        changed[roots - 1] = "  m_Roots: []"
    check(changed == original, "unrelated scene changes")


def verify(args):
    scene = PurePosixPath(args.scene)
    check(scene.as_posix() == args.scene and scene.parts[:1] == ("Assets",) and ".." not in scene.parts
          and "\\" not in args.scene and ":" not in args.scene and scene.suffix == ".unity"
          and re.fullmatch("/[A-Za-z_][A-Za-z0-9_-]*", args.marker) and args.version.strip(), "target")
    position(args.position, args.position)
    phases = {}
    for phase, commands in PHASES.items():
        phases[phase] = [read(args.capture / f"{phase}-{i:02}-{cmd}.json", True)
                         for i, cmd in enumerate(commands.split(), 1)]
    start, add, save, undo = (phases[p] for p in PHASES)
    cli, props = (read(args.capture / (key + ".json"), False) for key in CLI)
    session_id = start[1]["session"]
    check(isinstance(session_id, str) and session_id.strip(), "session")
    editors = set()
    for phase, rows in phases.items():
        editors.add(check_editor(rows[0], args, phase == "save"))
        check_console(rows[1])
        check(rows[1]["session"] == session_id, "session changed")
    check(len(editors) == 1, "editor changed")
    check_console(undo[10])
    check(undo[10]["session"] == session_id, "session changed")

    cursors = [r[1]["cursor"] for r in phases.values()] + [undo[10]["cursor"]]
    check(all(type(c) is int and c >= 0 for c in cursors) and cursors == sorted(cursors),
          "invalid console sequence")
    target = scene_asset(start[2])
    check(target[0] == args.scene, "wrong scene")
    for rows in (save, undo):
        check(scene_asset(rows[5]) == scene_asset(rows[7]) == target, "save or reopen")
        other, guid, _ = scene_asset(rows[6])
        check(other and other != args.scene and guid != target[1], "missing scene switch")
    count = one(start[3])["rootCount"]
    check(type(count) is int and count >= 0, "root count")
    for result, extra, dirty in ((start[3], 0, False), (add[2], 0, False), (save[2], 1, True),
                                 (undo[2], 1, False), (undo[9], 0, False)):
        scene_row = one(result)
        check(scene_row["path"] == args.scene and scene_row["isActive"] is True
              and scene_row["isLoaded"] is True and scene_row["isDirty"] is dirty
              and type(scene_row["rootCount"]) is int and scene_row["rootCount"] == count + extra,
              "open scene")
    check(add[3] in (None, []) and undo[8] in (None, []), "expected absent marker")
    created = (add[4], one(add[5]), one(save[3]), save[4])
    reopened = (cli, one(undo[3]), undo[4])
    ids = {local_id(row, "GameObject", target[1], args.marker) for row in created + reopened}
    for group in (created, reopened):
        check(len({row["instanceId"] for row in group}) == 1, "instance changed within one load")
    check(len(ids) == 1, "object changed")
    game = ids.pop()
    transform = local_id(props["component"], "Transform", target[1], args.marker)
    check(game != transform and props["component"]["instanceId"] != cli["instanceId"], "component identity")
    session["require_success"](props["properties"])
    position(props["properties"]["m_LocalPosition"], args.position)
    snapshots(args, game, transform, count)


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="MCP filenames use PHASE-NN-COMMAND.json. "
                                     + " ".join(f"{p}: {c}." for p, c in PHASES.items()))
    parser.add_argument("--capture", type=Path, required=True, help="Private directory of recorded responses")
    parser.add_argument("--project", required=True, help="Expected absolute project path at capture time")
    parser.add_argument("--version", required=True)
    parser.add_argument("--scene", required=True, help="Expected Assets/...unity path")
    parser.add_argument("--marker", required=True, help="Expected /RootName")
    parser.add_argument("--position", nargs=3, type=float, required=True, metavar=("X", "Y", "Z"))
    args = parser.parse_args()
    try:
        verify(args)
    except (OSError, KeyError, TypeError, IndexError, RecursionError, OverflowError, ValueError) as exc:
        # Keep paths, raw responses and arbitrary input fields out of shared summaries.
        reason = str(exc) if isinstance(exc, InvalidProof) else "invalid evidence"
        print(json.dumps({"result": "unverified", "reason": reason}))
        return 2
    print(json.dumps({"result": "verified", "scope": "recorded root marker and scene rollback"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
