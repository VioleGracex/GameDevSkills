"""verify_anim_quality.py - Automated pixel-shift, outline-flicker, stray-pixel & chroma-halo checker
for 2D animated GIF / WebP / PNG frame sequences.

Usage:
  python verify_anim_quality.py --input path/to/anim.webp [--loop]
"""
import argparse
import os
import sys
import numpy as np
from PIL import Image, ImageSequence


def load_frames(path):
    im = Image.open(path)
    if getattr(im, "is_animated", False):
        return [f.convert("RGBA").copy() for f in ImageSequence.Iterator(im)]
    return [im.convert("RGBA")]


def count_stray_pixels(alpha):
    """Count isolated visible pixels (alpha > 20) with 0 opaque 8-connected neighbors."""
    occ = (alpha > 20).astype(np.uint8)
    pad = np.pad(occ, 1, mode="constant")
    nbrs = (
        pad[:-2, :-2] + pad[:-2, 1:-1] + pad[:-2, 2:]
        + pad[1:-1, :-2] + pad[1:-1, 2:]
        + pad[2:, :-2] + pad[2:, 1:-1] + pad[2:, 2:]
    )
    return int(np.sum((occ == 1) & (nbrs == 0)))


def count_green_halo(arr):
    """Count visible semi/opaque pixels with strong excess green (leftover chroma fringe)."""
    r, g, b, a = arr[..., 0].astype(float), arr[..., 1].astype(float), arr[..., 2].astype(float), arr[..., 3]
    excess = g - np.maximum(r, b)
    return int(np.sum((a > 20) & (excess > 28.0)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, help="Path to animated .gif or .webp")
    p.add_argument("--loop", action="store_true", help="Check loop seam continuity between last frame and frame 0")
    args = p.parse_args()

    if not os.path.isfile(args.input):
        sys.exit(f"ERROR: File not found: {args.input}")

    frames = load_frames(args.input)
    n = len(frames)
    w, h = frames[0].size

    stray_counts = []
    halo_counts = []
    edge_jitters = []

    prev = None
    prev_edge = None
    for f in frames:
        arr = np.array(f, dtype=np.uint8)
        a = arr[..., 3]
        stray_counts.append(count_stray_pixels(a))
        halo_counts.append(count_green_halo(arr))

        # High-frequency horizontal+vertical gradient as proxy for outline/edge pixels
        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
        gy = np.abs(np.diff(lum, axis=0, prepend=lum[:1, :]))
        edge = (gx + gy) * (a > 20)

        if prev_edge is not None:
            # Mean absolute change on edge pixels (lower = smoother sub-pixel motion, higher = jagged shimmer)
            diff_e = float(np.abs(edge - prev_edge).mean())
            edge_jitters.append(diff_e)
        prev = arr
        prev_edge = edge

    loop_delta = None
    if args.loop and n >= 2:
        a0 = np.array(frames[0], dtype=np.float32)
        al = np.array(frames[-1], dtype=np.float32)
        loop_delta = float(np.abs(a0 - al).mean())

    avg_stray = sum(stray_counts) / n
    max_stray = max(stray_counts)
    avg_halo = sum(halo_counts) / n
    avg_jitter = sum(edge_jitters) / max(1, len(edge_jitters))
    max_jitter = max(edge_jitters) if edge_jitters else 0.0

    print(f"FILE: {os.path.basename(args.input)} ({w}x{h}, {n} frames)")
    print(f"  Stray isolated pixels:  avg={avg_stray:.1f}, max={max_stray}  [{'PASS' if max_stray <= 15 else 'WARN'}]")
    print(f"  Chroma-green halo px:   avg={avg_halo:.1f}  [{'PASS' if avg_halo <= 25 else 'WARN'}]")
    print(f"  Outline edge jitter:    avg={avg_jitter:.3f}, max={max_jitter:.3f}  (lower = smoother outlines)")
    if loop_delta is not None:
        print(f"  Loop seam delta:        {loop_delta:.2f}  [{'PASS' if loop_delta <= 8.0 else 'WARN'}]")

    verdict = "PASS" if (max_stray <= 15 and avg_halo <= 25 and (loop_delta is None or loop_delta <= 8.0)) else "NEEDS CLEANUP"
    print(f"VERDICT: {verdict}")


if __name__ == "__main__":
    main()
