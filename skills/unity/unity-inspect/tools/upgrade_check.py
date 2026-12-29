"""Read-only post-upgrade triage. No editor launch, refresh, writes or console clearing."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def compiler_errors(path):
    """Keep latest compiler errors and separately track failures across this invocation."""
    start, examples, seen = None, [], set()
    diagnostics, samples, review = Counter(), {}, Counter()
    patterns = {
        "shader": rb"^Shader error(?: in |:)",
        "uxml": rb"\.uxml \(\d+,\d+\): Semantic - Could not parse attribute value:",
        "build": rb"^(?:BuildFailedException:|Build completed with a result of 'Failed'|Error building Player|BuildFailed:)",
        "audio_effect": rb"^(?:Error building Player: )?Effect .{1,160} could not be found\. Check that the project contains the correct native audio plugin",
        "exception": rb"^(?:[A-Za-z_][\w.]*Exception|Exception|Assertion failed): ",
        "missing_script": rb"^The referenced script .+ is missing",
    }
    tests = [(key, re.compile(pattern)) for key, pattern in patterns.items()]
    with path.open('rb') as f:
        remaining = path.stat().st_size
        line_no = 0
        while remaining:
            line = f.readline(min(remaining, 1024 * 1024))
            if not line:
                break
            remaining -= len(line)
            line_no += 1
            if b'Starting:' in line and b'bee_backend' in line:
                examples, seen, start = [], set(), line_no
            if line.startswith(b"Serialized reference type mismatch:"):
                review["serialized_reference_type"] += 1
            elif line.startswith(b"Rig Error:"):
                review["rig_import_message"] += 1
            elif b"below the supported minimum" in line:
                review["old_importer"] += 1
            for category, pattern in tests:
                if pattern.search(line[:4096]):
                    diagnostics[category] += 1
                    samples.setdefault(category, line[:300].decode('utf-8', 'replace').strip())
                    # Preserve both the packaging stage and a more specific cause.
                    if category != "build":
                        break
            if b'error CS' not in line:
                continue
            text = line[:4096].decode('utf-8', 'replace').strip()
            match = re.search(r'\berror (CS[0-9]+):\s*(.{0,400})', text)
            if not match:
                continue
            location = text[:match.start()].strip(' :').replace('\\', '/')
            key = (location, *match.groups())
            if key not in seen and len(examples) < 30:
                examples.append(dict(location=location[-200:], code=key[1], detail=key[2]))
            if len(seen) < 10000:
                seen.add(key)
    return dict(last_build=start, distinct_minimum=len(seen), examples=examples,
                diagnostics=dict(diagnostics), diagnostic_examples=samples, review_counts=dict(review))


def batch(path, exit_code):
    """A clean compile or exit code alone is not proof of a working editor."""
    if path is None or not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Provide a non-empty log from the same completed batch process")
    log = compiler_errors(path)
    reasons = list(log["diagnostics"])
    if log["distinct_minimum"]:
        reasons.append("compiler_errors")
    if exit_code != 0:
        reasons.append("process_failed")
    return dict(result="blocked" if reasons else "no_errors_observed",
                evidence="batch_log_only", exit_code=exit_code, reasons=reasons, compiler=log)


def check_mirrors(report, pairs):
    """Compare only user-selected source/output pairs from exact-copy importers."""
    for source, output in pairs:
        if source.samefile(output) or not source.is_file() or not output.is_file():
            raise ValueError("Select two distinct regular files for an exact copy check")
        with source.open('rb') as src, output.open('rb') as dest:
            matches = hashlib.file_digest(src, 'sha256').digest() == hashlib.file_digest(dest, 'sha256').digest()
        report.setdefault("mirrors", []).append(dict(source=source.name, output=output.name, matches=matches))
        if not matches and "template_mismatch" not in report["reasons"]:
            report["reasons"].append("template_mismatch")
            report["result"] = "blocked"


def assess(editor, console, sample, version, log):
    reasons = []
    if editor.get("unityVersion") != version or not version:
        reasons.append("version_mismatch")
    if (editor.get("status") != "ready" or editor.get("compiling") is not False
            or editor.get("domainReloadInProgress") or editor.get("playMode") != "stopped"):
        reasons.append("editor_busy_or_unverified")
    truth = console.get("groundTruth") or {}
    reasons.extend(log.get("diagnostics", {}))
    if truth.get("compilationFailed") is True or log["examples"]:
        reasons.append("compiler_errors")
    elif truth.get("compilationFailed") is not False or truth.get("compiling") is not False:
        reasons.append("compiler_unverified")
    counts = console.get("counts") or {}
    signals = [truth.get("consoleErrors"), counts.get("error")]
    if not any(type(v) is int and v >= 0 for v in signals):
        reasons.append("missing_error_counts")
    if truth.get("seeded") is False or console.get("reset") or sample.get("reset"):
        reasons.append("incomplete_console")
    if sample.get("session") and console.get("session") != sample["session"]:
        reasons.append("session_changed")
    entries = sample.get("entries")
    if not isinstance(entries, list):
        reasons.append("missing_sample")
        entries = []
    groups = Counter()
    for entry in entries:
        frames = str(entry.get("stackTrace") or "").splitlines()
        site = next((f for f in frames if "Assets/" in f or "Packages/" in f), next(iter(frames), ""))
        groups[(str(entry.get("message", ""))[:280], site[:230])] += 1
    if groups or any(type(v) is int and v > 0 for v in signals):
        reasons.append("console_errors")
    if any(n >= 3 for n in groups.values()):
        reasons.append("repeated_exception")
    return dict(result="blocked" if reasons else "no_errors_observed", reasons=reasons,
                version=version, editor_status=editor.get("status"), compiler=log,
                ground_truth_errors=signals[0], buffered_errors=signals[1],
                sample_count=len(entries), sample_groups=[
                    dict(message=m, frame=f, occurrences=n) for (m, f), n in groups.most_common(5)])


def inspect(project, logfile):
    project = project.resolve(strict=True)
    version_file = project / "ProjectSettings/ProjectVersion.txt"
    version = next((s.split(":", 1)[1].strip() for s in version_file.read_text(
        encoding="utf-8-sig").splitlines() if s.startswith("m_EditorVersion:")), None)

    def cli(*args):
        process = subprocess.run(["unity", "command", *args, "--project-path", str(project),
                                  "--caller", "plugin", "--skill", "unity-cli", "--format", "json",
                                  "--non-interactive"], cwd=project, capture_output=True, timeout=20)
        if process.returncode:
            raise ValueError(f"{' '.join(args[:2])} unavailable. Check the selected instance and Safe Mode.")
        return json.loads(process.stdout.decode("utf-8-sig"))

    status = cli("editor", "status")
    if not status.get("projectPath") or Path(status["projectPath"]).resolve() != project:
        raise ValueError("Wrong or unidentified Editor")
    log = compiler_errors(logfile) if logfile else dict(last_build=None, distinct_minimum=0, examples=[])
    snapshot = cli("console", "status")
    entries = cli("console", "get", "--level", "error", "--tail", "64")
    return assess(status, snapshot, entries, version, log)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--project", type=Path, help="Query an open Editor by absolute project path")
    target.add_argument("--batch-exit", type=int, help="Read only --log with this recorded process exit code")
    parser.add_argument("--log", type=Path, help="Explicit matching Editor log from this run")
    parser.add_argument("--mirror", nargs=2, type=Path, action="append", default=[],
                        metavar=("SOURCE", "OUTPUT"), help="Required byte-identical template and generated file")
    args = parser.parse_args()
    try:
        report = (inspect(args.project, args.log) if args.project is not None
                  else batch(args.log, args.batch_exit))
        check_mirrors(report, args.mirror)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps(dict(result="unverified", error=str(exc)[:280])))
        sys.exit(2)
    print(json.dumps(report, indent=2))
    sys.exit(1 if report["reasons"] else 0)
