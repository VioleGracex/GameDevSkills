"""Stream aligned raw RGBA8 runs. Report exact mismatches and where to inspect them."""
import argparse
import csv
import json
from pathlib import Path
import sys

try:
    import numpy as np
except ImportError:
    np = None


def keys(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src, strict=True)
        names = next(reader, [])
        if len(set(names)) != len(names) or not fields or len(set(fields)) != len(fields):
            raise ValueError("ambiguous headers or route keys")
        columns = [names.index(k) for k in ("index", *fields)]
        for idx, row in enumerate(reader):
            if len(names) != len(row) or row[columns[0]] != str(idx):
                raise ValueError(f"expected consecutive zero-based index {idx}")
            key = tuple(row[i] for i in columns[1:])
            if not all(v.strip() for v in key):
                raise ValueError("empty route field")
            yield key


def compare(left, right, width, height, fields, threshold=12):
    if np is None:
        raise ValueError("NumPy required for raw comparisons")
    if not (1 <= width <= 8192 and 1 <= height <= 8192 and width * height <= 16777216):
        raise ValueError("invalid or oversized frame")
    if not 0 <= threshold <= 255 or "index" in fields:
        raise ValueError("invalid threshold or redundant index")
    refs = [p / "frames.rgba" for p in (left, right)]
    if refs[0].samefile(refs[1]):
        raise ValueError("independent capture files required")
    sizes = [p.stat().st_size for p in refs]
    stride = width * height * 4
    if not sizes[0] or sizes[0] != sizes[1] or sizes[0] % stride:
        raise ValueError("empty, truncated or mismatched RGBA streams")
    total = sizes[0] // stride
    traces = [keys(p / "trace.csv", fields) for p in (left, right)]
    peak = changed = visible = samples = 0
    worst = first = None
    with refs[0].open("rb") as a, refs[1].open("rb") as b:
        for i in range(total):
            ka, kb = [next(t, None) for t in traces]
            if ka is None or ka != kb:
                raise ValueError(f"route mismatch or missing row at index {i}")
            x, y = a.read(stride), b.read(stride)
            if len(x) != stride or len(y) != stride:
                raise ValueError("incomplete frame")
            if x == y:
                continue
            changed += 1
            if first is None:
                first = i
            diff = np.abs(np.frombuffer(x, np.uint8).astype(np.int16) - np.frombuffer(y, np.uint8))
            peak = max(peak, int(diff.max()))
            mask = diff.reshape(height, width, 4).max(2) > threshold
            hits = int(mask.sum())
            if hits:
                visible += 1
                samples += hits
                if worst is None or hits > worst["pixels"]:
                    rows = np.flatnonzero(mask.any(axis=1))
                    cols = np.flatnonzero(mask.any(axis=0))
                    worst = {"index": i, "pixels": hits,
                             "box_xyxy_inclusive": [int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])]}
        if a.read(1) or b.read(1) or any(next(t, None) is not None for t in traces):
            raise ValueError("unexpected extra data")
    return {"frames": total, "width": width, "height": height, "route_keys": fields,
            "bit_exact": changed == 0, "unequal_frames": changed, "first_difference": first,
            "max_channel_delta": peak, "threshold": threshold, "frames_above_threshold": visible,
            "pixels_above_threshold": samples, "worst_above_threshold": worst}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--width", required=True, type=int)
    parser.add_argument("--height", required=True, type=int)
    parser.add_argument("--key", required=True, action="append", help="repeat for every route field")
    parser.add_argument("--threshold", type=int, default=12)
    parser.add_argument("--require-exact", action="store_true")
    args = parser.parse_args()
    try:
        result = compare(args.baseline, args.candidate, args.width, args.height, args.key, args.threshold)
        print(json.dumps(result, indent=2))
        return int(args.require_exact and not result["bit_exact"])
    except OSError as exc:
        print(f"Capture unavailable: {type(exc).__name__}", file=sys.stderr)
    except (ValueError, csv.Error) as exc:
        print(f"Invalid comparison: {exc}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
