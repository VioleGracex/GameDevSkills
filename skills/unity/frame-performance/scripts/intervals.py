"""Report over-budget intervals in one consecutive CSV series. No capture or display inference."""
import argparse
import csv
import json
import math
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import sys


SCOPES = ("operation", "application", "display", "gpu-pass")


def positive(value):
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("invalid number") from exc
    if not number.is_finite() or not math.isfinite(float(number)) or float(number) <= 0:
        raise ValueError("expected finite positive timing")
    return number


def analyze(source, *, scope, budget_ms, index="index", column="frame_ms", unit="ms"):
    budget = positive(budget_ms)
    if scope not in SCOPES or unit not in ("ms", "us") or column == index:
        raise ValueError("invalid scope, unit or column selection")
    reader = csv.reader(source, strict=True)
    names = next(reader, [])
    if len(set(names)) != len(names) or not all(n.strip() for n in names):
        raise ValueError("ambiguous CSV headers")
    position, duration = names.index(index), names.index(column)
    values = []
    first = None
    start = None
    peak = None
    longest = None
    count = bursts = 0
    for row in reader:
        if len(row) != len(names) or not re.fullmatch(r"[0-9]+", row[position]):
            raise ValueError(f"line {reader.line_num}: invalid row or index")
        key = int(row[position])
        if first is None:
            first = key
        if key != first + len(values):
            raise ValueError(f"line {reader.line_num}: duplicate, gap or out-of-order index")
        try:
            ms = positive(row[duration])
            if unit == "us":
                sign, digits, exponent = ms.as_tuple()
                ms = positive(Decimal((sign, digits, exponent - 3)))
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: invalid duration") from exc
        values.append(ms)
        if peak is None or ms > peak["ms"]:
            peak = {"index": key, "ms": ms}
        if ms <= budget:
            start = None
            continue
        count += 1
        if start is None:
            start = key
            bursts += 1
        size = key - start + 1
        if longest is None or size > longest["samples"]:
            longest = {"first": start, "last": key, "samples": size}
    if not values:
        raise ValueError("empty series")
    values.sort()
    size = len(values)
    ranks = {f"p{q}": values[(q * size - 1) // 100] for q in (50, 95, 99)}
    return {
        "scope": scope, "column": column, "input_unit": unit,
        "samples": size, "first_index": first, "last_index": first + size - 1,
        "budget_ms": float(budget), "nearest_rank_ms": {k: float(v) for k, v in ranks.items()},
        "peak": {"index": peak["index"], "ms": float(peak["ms"])},
        "over_budget_samples": count, "over_budget_percent": 100 * count / size,
        "bursts": bursts, "longest_burst": longest,
        "warnings": ["fewer than 100 samples, p99 has limited resolution"] if size < 100 else [],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--scope", required=True, choices=SCOPES)
    parser.add_argument("--budget-ms", required=True)
    parser.add_argument("--index", default="index")
    parser.add_argument("--column", default="frame_ms")
    parser.add_argument("--unit", choices=("ms", "us"), default="ms")
    args = vars(parser.parse_args())
    try:
        with args.pop("csv_path").open(encoding="utf-8-sig", newline="") as source:
            report = analyze(source, **args)
        print(json.dumps(report, allow_nan=False, indent=2))
    except OSError as exc:
        print(f"CSV unavailable: {type(exc).__name__} (errno {exc.errno})", file=sys.stderr)
        return 2
    except (ValueError, csv.Error) as exc:
        print(f"Invalid series: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
