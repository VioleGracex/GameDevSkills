"""Compare recorded Unity CLI and Pipeline MCP status reads without opening a project."""
import argparse
import json
from pathlib import Path, PurePosixPath, PureWindowsPath


# Local trust limit for a quiet capture: four nominal 250 ms Pipeline sampling intervals.
MAX_SAMPLE_AGE_MS = 1_000


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON field")
    return result


def require_success(value):
    if (not isinstance(value, dict) or "error" in value or value.get("errors")
            or value.get("isError", False) is not False or value.get("success", True) is not True):
        raise ValueError("invalid or unsuccessful response")


def payload(value, mcp):
    """Require an actual tools/call result on the MCP side, not a catalog or CLI copy."""
    require_success(value)
    if mcp:
        if "jsonrpc" in value:
            if value["jsonrpc"] != "2.0":
                raise ValueError("invalid RPC response")
            value = value["result"]
            require_success(value)
        blocks = value["content"]
        if not isinstance(blocks, list) or len(blocks) != 1 or blocks[0]["type"] != "text":
            raise ValueError("expected one MCP text result")
        text = json.loads(blocks[0]["text"], object_pairs_hook=unique_fields)
        status = payload(text, False)
        if "structuredContent" in value:
            structured = payload(value["structuredContent"], False)
            # Ignore object ordering while preserving type distinctions such as false vs 0.
            canonical = json.dumps(status, sort_keys=True, allow_nan=False)
            if canonical != json.dumps(structured, sort_keys=True, allow_nan=False):
                raise ValueError("conflicting MCP results")
        return status
    if "success" in value or "data" in value:
        if value.get("success") is not True:
            raise ValueError("unsuccessful command")
        value = value["data"]
        require_success(value)
        if "success" in value or "data" in value:
            raise ValueError("ambiguous nested status")
    return value


def project_key(value):
    # Compare recorded paths lexically, even on a different OS. Never resolve a supplied path.
    if not isinstance(value, str) or "\0" in value:
        raise ValueError("invalid project path")
    path = PureWindowsPath(value) if PureWindowsPath(value).is_absolute() else PurePosixPath(value)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("expected absolute project path")
    return path


def assess(project, version, editor, console, mcp_editor, mcp_console):
    blocked, unknown = [], []
    if not isinstance(version, str) or not version.strip():
        raise ValueError("missing version")
    target = project_key(project)
    identity = {}
    for channel, raw_editor, raw_console in (("cli", editor, console), ("mcp", mcp_editor, mcp_console)):
        def check(data, key, expected, label):
            actual = data.get(key)
            if type(actual) is not type(expected) or (isinstance(actual, int) and actual < 0):
                unknown.append(f"{channel}.{label}")
            elif actual != expected:
                blocked.append(f"{channel}.{label}")

        for kind, raw in (("editor", raw_editor), ("console", raw_console)):
            try:
                status = payload(raw, channel == "mcp")
            except (KeyError, TypeError, ValueError, RecursionError):
                unknown.append(f"{channel}.{kind}.response")
                continue
            if kind == "editor":
                try:
                    if project_key(status.get("projectPath")) != target:
                        blocked.append(f"{channel}.projectPath")
                except ValueError:
                    unknown.append(f"{channel}.projectPath")
                for key, expected in (("unityVersion", version), ("status", "ready"), ("compiling", False),
                                      ("domainReloadInProgress", False), ("playMode", "stopped"),
                                      ("sceneDirty", False)):
                    check(status, key, expected, key)
                if "compilationFailed" in status:
                    check(status, "compilationFailed", False, "compilationFailed")
                stable = (("codeLoadCount", int), ("role", str), ("instanceName", str))
            else:
                for key in ("reset", "dropped"):
                    if status.get(key) is not False:
                        unknown.append(f"{channel}.{key}")
                for section, fields in (("counts", {"error": 0}),
                                        ("groundTruth", {"compilationFailed": False, "compiling": False,
                                                         "consoleErrors": 0})):
                    data = status.get(section)
                    if not isinstance(data, dict):
                        unknown.append(f"{channel}.{section}")
                        continue
                    if section == "groundTruth":
                        # Pipeline computes age at read time. Historic captures remain usable.
                        age = data.get("ageMs")
                        if type(age) is not int or not 0 <= age <= MAX_SAMPLE_AGE_MS:
                            unknown.append(f"{channel}.groundTruth.ageMs")
                            continue
                        if data.get("seeded") is not True:
                            unknown.append(f"{channel}.groundTruth.seeded")
                    for key, expected in fields.items():
                        check(data, key, expected, f"{section}.{key}")
                stable = (("session", str), ("cursor", int))
            for key, field_type in stable:
                value = status.get(key)
                minimum = 1 if key == "codeLoadCount" else 0
                if type(value) is not field_type or (value < minimum if field_type is int else not value.strip()):
                    unknown.append(f"{channel}.{key}")
                elif value != identity.setdefault(key, value):
                    unknown.append(f"changed.{key}")
    return {"result": "blocked" if blocked else "unverified" if unknown else "ready",
            "blockers": blocked, "unverified": unknown}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Expected absolute project path at capture time")
    parser.add_argument("--version", required=True, help="Expected exact Unity version")
    for option in ("editor", "console", "mcp-editor", "mcp-console"):
        parser.add_argument("--" + option, required=True, type=Path, metavar="FILE")
    args = parser.parse_args()
    records = []
    try:
        for field in ("editor", "console", "mcp_editor", "mcp_console"):
            records.append(json.loads(getattr(args, field).read_text(encoding="utf-8-sig"),
                                      object_pairs_hook=unique_fields))
    except (OSError, ValueError, RecursionError):
        report = {"result": "unverified", "blockers": [], "unverified": [f"invalid.{field}"]}
    else:
        try:
            report = assess(args.project, args.version, *records)
        except ValueError:
            report = {"result": "unverified", "blockers": [], "unverified": ["invalid.target"]}
    print(json.dumps(report, indent=2))
    return {"ready": 0, "blocked": 1, "unverified": 2}[report["result"]]


if __name__ == "__main__":
    raise SystemExit(main())
