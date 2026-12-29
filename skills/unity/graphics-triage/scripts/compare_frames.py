"""Check a controlled slowdown in three matched local frame series. Python 3.11+."""
import argparse
import json
import math
from pathlib import Path
import statistics
import sys


CONTEXT = (
    "source", "scope", "scene", "camera_route", "frame_key", "seed", "engine",
    "build_configuration", "platform", "os", "cpu", "gpu", "driver", "graphics_api",
    "resolution", "render_scale", "quality", "frame_generation", "sync", "capture_tool",
    "capture_settings", "memory_counter", "experiment",
)
CHANNELS = ("cpu_ms", "gpu_ms")
METRICS = tuple(f"{name}_{tail}" for name in CHANNELS for tail in ("p95", "p99")) + ("peak_vram_mib",)
IDENTITY = ("build_id", "run_id", "trace_id", "still_id", "variant")


def positive(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def require_labels(record, fields):
    for key in fields:
        if not isinstance(record[key], str) or record[key].lower().strip() in ("", "unknown", "n/a"):
            raise ValueError(f"Missing label: {key}")
        if record[key] != record[key].strip():
            raise ValueError(f"Untrimmed label: {key}")


def summarize(run):
    context = run["context"]
    require_labels(context, CONTEXT)
    require_labels(run, IDENTITY)
    if context["source"] not in ("synthetic", "recorded"):
        raise ValueError("Invalid source")
    if context["scope"] not in ("player", "editor", "offscreen", "simulator", "device"):
        raise ValueError("Invalid measurement scope")
    if type(run["warmup_frames"]) is not int or run["warmup_frames"] < 300:
        raise ValueError("Require at least 300 warmup frames")
    rows = run["samples"]
    if not isinstance(rows, list) or len(rows) < 1000:
        raise ValueError("Require at least 1000 post-warmup samples")
    for i, row in enumerate(rows):
        if type(row["index"]) is not int or row["index"] != i:
            raise ValueError(f"Missing or reordered frame at {i}")
        for channel in CHANNELS:
            if not positive(row[channel]):
                raise ValueError(f"Invalid {channel} at frame {i}")
    peak = run["peak_vram_mib"]
    if ((peak is None) != (context["memory_counter"] == "unavailable")
            or peak is not None and not positive(peak)):
        raise ValueError("Expected positive VRAM peak or null with unavailable counter")
    values = {"peak_vram_mib": peak}
    for channel in CHANNELS:
        cuts = statistics.quantiles((row[channel] for row in rows), n=100, method="inclusive")
        values.update({f"{channel}_p95": cuts[94], f"{channel}_p99": cuts[98]})
    return values


def compare(control, candidate, repeat, metric, min_increase_percent):
    if metric not in METRICS or not positive(min_increase_percent):
        raise ValueError("Declare the expected metric and a positive increase threshold")
    runs = (control, candidate, repeat)
    a, b, c = map(summarize, runs)
    blockers = []
    left = control["context"]
    for side, run in (("candidate", candidate), ("repeat", repeat)):
        right = run["context"]
        for key in sorted(left.keys() | right.keys()):
            if (key not in left or key not in right or
                    json.dumps(left[key], sort_keys=True, allow_nan=False)
                    != json.dumps(right[key], sort_keys=True, allow_nan=False)):
                blockers.append(f"{side}.context.{key}")
        if len(control["samples"]) != len(run["samples"]):
            blockers.append(f"{side}.sample_count")
        for key in ("build_id", "warmup_frames"):
            if control[key] != run[key]:
                blockers.append(f"{side}.{key}")
    for key in ("run_id", "trace_id"):
        if len({run[key] for run in runs}) != 3:
            blockers.append(f"duplicate_{key}")
    if control["variant"] == candidate["variant"] or control["variant"] != repeat["variant"]:
        blockers.append("variant_sequence")
    if any(values[metric] is None for values in (a, b, c)):
        blockers.append("unavailable_target")

    def changes(before, after):
        result = {}
        for key in METRICS:
            if before[key] is not None:
                delta = after[key] - before[key]
                result[key] = dict(delta=delta, percent=100 * delta / before[key])
        return result

    def reaches_threshold(value):
        # Linear interpolation can move an exact decimal boundary by a few ULPs.
        return value >= min_increase_percent or math.isclose(value, min_increase_percent, rel_tol=1e-12)

    differences = {}
    verdict = "incomparable"
    if not blockers:
        differences = dict(load_vs_control=changes(a, b), load_vs_repeat=changes(c, b),
                           repeat_vs_control=changes(a, c))
        if reaches_threshold(abs(differences["repeat_vs_control"][metric]["percent"])):
            verdict = "unstable_control"
        elif all(reaches_threshold(differences[key][metric]["percent"])
                 for key in ("load_vs_control", "load_vs_repeat")):
            verdict = "degradation_detected"
        else:
            verdict = "degradation_not_reproduced"

    def evidence(run, values):
        return dict(context=run["context"], measured_frames=len(run["samples"]), values=values,
                    **{k: run[k] for k in (*IDENTITY, "warmup_frames")})

    return dict(verdict=verdict, blockers=blockers, metric=metric, min_increase_percent=min_increase_percent,
                control=evidence(control, a), candidate=evidence(candidate, b), repeat=evidence(repeat, c),
                changes=differences, evidence="supplied_samples_only", quality_reviewed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("repeat", type=Path)
    parser.add_argument("--metric", required=True, choices=METRICS)
    parser.add_argument("--min-increase-percent", required=True, type=float)
    args = parser.parse_args()
    try:
        runs = [json.loads(p.read_text(encoding="utf-8-sig")) for p in (args.control, args.candidate, args.repeat)]
        report = compare(*runs, args.metric, args.min_increase_percent)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        print(f"Invalid frame evidence: {error}", file=sys.stderr)
        return 2
    return int(report["verdict"] != "degradation_detected")


if __name__ == "__main__":
    sys.exit(main())
