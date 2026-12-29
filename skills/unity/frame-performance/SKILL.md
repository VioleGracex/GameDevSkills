---
name: frame-performance
description: "Low fps: compare two performance recordings, CPU or GPU spikes, p95 and p99. Reads reports only."
---

# Frame performance

For first-use shader stalls and PSO precreation compare [first use, total cost and reverse order](references/first-use.md).

For isolated Unity Player captures check identical build files and recorded driver version. A hidden window can emit plausible frame indices with zero GPU and Present fields. Reject these for presentation claims. Direct D3D11 query results around Camera.Render measure an offscreen interval. Validate timestamp frequency, disjoint status, changing source images and geometry counters. Confirm a known double workload using both primitives and pixel invocations. A reproducible example is available in tests/frame_lab of the Studio Kit checkout.

Use this skill for “сравни два прогона”, “почему рывок”, “проверь ускорение”, “compare these benchmarks” or “analyze this CPU/GPU spike”. Reply in the user's language. For a visual defect without timing evidence, use an available visual-review workflow instead.

This first release analyzes existing local evidence. It never starts an editor, game, profiler, capture, network request or installation; never changes game, driver, power or graphics settings. Do not treat missing evidence as permission to collect it. Preserve originals and identify historical evidence as historical.

For a raw CSV, long frame, burst, frame pacing or target-device trace start with [intervals and device checks](references/intervals.md). Use the bundled [single-series reader](scripts/intervals.py) to locate consecutive overruns before comparing runs. Keep source indices and distinguish pass timings from presentation.

## Compare supplied reports

Run the bundled script from this skill directory (Python 3.11+, standard library):

```powershell
python -B -X utf8 scripts/compare_runs.py baseline.json candidate.json --format markdown
```

Default JSON output preserves every comparison blocker, supplied channel, mean, p95 and p99. Exit codes: `0` means timings were comparable, including a regression; `1` means comparison was blocked; `2` means invalid input. A zero exit code does not mean acceptance or acceleration. Read `verdict`, `quality`, `gain_claim_allowed`, `unmeasured` and `limits`.

Accepted inputs are full `render-lab-inspect` scanner JSON reports or their `metrics` objects:

- `frame_samples`: `frame_ms`, optional `cpu_ms` and `gpu_ms`, statistics `mean/p95/p99`.
- `render_lab_raw`: `cpuFrameMs`, `cpuMainMs`, `cpuRenderMs`, `cpuPresentWaitMs`, `gpuMs`, statistics `avg/p95/p99/zero_samples`.
- `render_lab_summary`: explicitly select a zero-based `--baseline-run N` / `--candidate-run N` when there is more than one `runs` entry. Summaries remain blocked because they cannot establish raw-frame tails, warmup and counts. Keep their observations; never invent CPU p99 or frame p95 from GPU percentiles. Older reports without a format are recognized only from these unambiguous layouts.

Warm steady-state comparisons require at least 300 recorded warmup frames and 1,000 measured frames, with sample phase `warm`. Input rows must already exclude warmup. Cold runs and unknown warmup remain visible but cannot establish a warm-run improvement. Do not relax these checks to make historical evidence pass. A scanner's green protocol flag does not replace checking the fields.

The recorded `context` must identify scene, camera route, resolution, graphics API, GPU, Unity version, quality preset and window mode, plus CPU, OS, driver, platform, scripting backend, render scale, vsync, target frame rate, display frequency, frame generation, editor/player scope, sample phase, capture tool/settings and build configuration. The exact JSON keys are `REQUIRED_CONTEXT` in [scripts/compare_runs.py](scripts/compare_runs.py). Both builds need a `build_id`; it may differ. All other context fields, including extra settings such as MSAA, must match. Only `build_id`, `run_id`, `timestamp` and `change_description` are allowed to differ. Build configuration should include development/deep-profiling settings.

If genuine metadata was recorded separately, pass `--baseline-context metadata-before.json --candidate-context metadata-after.json`. Each file is a context object. Supplements fill gaps; conflicting recorded values are rejected. Never infer metadata from a filename, installed package, current editor state or the other run. Metadata supplements remain supplied claims, not independently verified conditions.

Without a paired quality review the script can report timing changes but cannot allow a gain claim. Supply `--quality-review quality.json` only for an actual comparison of existing stills and motion:

```json
{
  "baseline_build_id": "before-001",
  "candidate_build_id": "after-001",
  "status": "equivalent",
  "stills_checked": true,
  "motion_checked": true,
  "evidence": ["paired-camera-view", "paired-turn-and-contact-clip"],
  "regressions": []
}
```

Use evidence identifiers that resolve to real local review artifacts. Compare the same camera and adjacent motion for shadows, detail, clarity, trails, stutter and generated-frame artifacts. Use `degraded` and list observed losses in `regressions`; any recorded regression overrides an `equivalent` label. Unreviewed quality stays `not_checked`. Missing/stale build identities, missing artifacts or unchecked motion must not be presented as parity. The script validates the review structure and identity claims; the agent must inspect its evidence. A review is not an input-latency measurement.

Interpret all means and tails. A lower mean with worse p95/p99 is a mixed result. Defaults of 2% relative and 0.1 ms absolute tolerance suppress tiny descriptive differences; `--relative-tolerance-percent` and `--absolute-tolerance-ms` set pre-agreed tolerances, not statistical confidence. No repeatability claim follows from two reports. A gain claim is limited to supplied timing channels with no measured regression and reviewed equivalent quality.

## Diagnose the cause from existing evidence

Keep observations, hypotheses and missing evidence separate. Averages alone cannot locate a bottleneck. Use an existing event window around the spike, identify the clock and marker semantics, and correlate the main, render and worker threads with GPU queues and presentation. CPU/GPU intervals overlap; never add them. Present waits can reflect sync, a limiter or queueing, rather than CPU work. `cpuFrameMs` is not displayed frame time; neither summary `fps` nor `1000/gpuMs` proves real-frame throughput, generated-frame throughput or responsiveness. Keep genuine frame intervals, displayed output and input latency separate.

Choose a reader for an already supplied artifact, checking actual local support first:

| Evidence/question | Appropriate reader, when available |
|---|---|
| Unity scripts, GC, physics, loading, jobs and waits | CPU Timeline; Frame Debugger for pass/state inspection; Memory Profiler for supplied snapshots |
| D3D12 CPU/GPU overlap or a stall | PIX Timing `.wpix`; DxDmp for `.dxdmp`; they are distinct formats and connections |
| Expensive GPU pass, shader or resource | Nsight Graphics, RenderDoc or Radeon GPU Profiler for supported adapters/artifacts |
| Instrumented native engine | Existing Tracy trace, with recording overhead documented |
| Android / Apple device evidence | Existing Perfetto / Android Performance Analyzer, compatible AGI or Metal captures from that device |

Tool discovery or a successful status call is not a capture, supported artifact or working analysis. Never enable a profiler through this workflow. If no compatible reader exists, report that limitation. Do not assume tools from a personal machine are present elsewhere.

For CPU, examine scripts, GC, jobs/physics utilization, IO and loading waits. For GPU, examine resolution, shadow/transparent/reflection/fog passes, shader variants and resource pressure. For isolated spikes, examine shader/PSO warmup and streaming. Measure memory interpretations separately: managed/native/VRAM, baseline/peak/recovery and shared memory on integrated GPUs. If the supplied formats contain none of those signals, write “no data”, not zero or “stable”.

Return the comparison verdict and its blockers first, then a short CPU/GPU/tail table, quality losses, unmeasured memory/latency/output, and the strongest supported cause or explicitly labeled hypothesis. Propose the smallest next verification and a reversible change only where the evidence supports it. A new measurement, game modification or publication is a separate task requiring its own authorization. Do not mark the broader performance-validation milestone complete merely because this offline comparator passes tests.

## Full description (for search)
Сравнить записи производительности, разобрать просадку CPU/GPU, p95/p99 и условия замера. Compare supplied frame-performance reports and profiler evidence; distinguish timing changes, visual tradeoffs and missing data. Does not start captures or optimize a game automatically.
