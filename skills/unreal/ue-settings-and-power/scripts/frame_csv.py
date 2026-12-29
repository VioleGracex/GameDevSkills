"""Read Unreal CSV profiler files: how even the frames are and what costs the most.

    python frame_csv.py <file.csv> [more.csv ...] [--skip 300]

--skip leaves out the first frames (loading). Prints one block per file. Reads only.
"""
import argparse, csv, statistics as S
from pathlib import Path

csv.field_size_limit(10 ** 8)


def read(path, skip):
    rows = list(csv.reader(open(path, encoding="utf-8", errors="ignore")))
    head = rows[0]
    if "FrameTime" not in head:
        raise SystemExit(f"{path}: no FrameTime column, not a CSV profiler file")
    # the file repeats its header and ends with metadata
    body = [r for r in rows[1:] if len(r) >= len(head) - 3 and r[0] != head[0] and not r[0].startswith("[")][skip:-5]
    if len(body) < 60:
        raise SystemExit(f"{path}: only {len(body)} frames left after --skip {skip}")

    def col(i):
        out = []
        for r in body:
            try: out.append(float(r[i]))
            except (ValueError, IndexError): out.append(0.0)
        return out
    return head, col


def report(path, skip):
    head, col = read(path, skip)
    f = col(head.index("FrameTime")); q = sorted(f); n = len(q)
    print(f"== {Path(path).name}: {n} frames, mean {S.mean(f):.2f} ms, p50 {q[n // 2]:.2f}, p95 {q[int(n * .95)]:.2f}, p99 {q[int(n * .99)]:.2f}, "
          f"longest {q[-1]:.1f}, over 20 ms: {sum(x > 20 for x in f)}, over 33 ms: {sum(x > 33 for x in f)}")
    print("   threads:", ", ".join(f"{k} {S.mean(col(head.index(k))):.2f}" for k in ("GameThreadTime", "RenderThreadTime", "RHIThreadTime", "GPUTime") if k in head))
    for name, keep in (("GPU", lambda k: k.startswith("GPU/")), ("game thread", lambda k: "xclusive/GameThread" in k and "Wait" not in k)):
        top = sorted(((S.mean(col(i)), k.split("/")[-1]) for i, k in enumerate(head) if keep(k)), reverse=True)[:10]
        print(f"   {name}:", ", ".join(f"{k} {v:.2f}" for v, k in top) or "not recorded")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("files", nargs="+"); a.add_argument("--skip", type=int, default=300); a = a.parse_args()
    for p in a.files: report(p, a.skip)
