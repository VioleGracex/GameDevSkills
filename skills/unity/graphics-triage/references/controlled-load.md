# Controlled load and recovery

For ordinary supplied Unity reports use frame-performance. This protocol tests whether a deliberate cost is visible in raw frame series from one build. The comparator runs offline. It cannot start a game, enable instrumentation, inspect images or verify labels against hardware.

## Evidence to collect

1. On a permitted isolated test build preselect one scene, repeatable camera route, frame marker and one change. Example for a GPU trial: toggle one extra pass on a private render target with the same workload. Verify that it executes in a trace. Use separate experiments for a CPU load or a larger resident allocation. Record the expected metric and minimum meaningful increase above observed run noise before inspecting results.
2. Keep the executable, configuration, resolution, sync, history, visual settings, seed and profiler settings fixed. Record control A, load B and restored A in separate runs. Use the same warmup of at least 300 frames, then equal lengths of at least 1,000 frames. Keep captures with high replay overhead separate from timing samples. Store trace and still identifiers per run. Review the same marked frame and adjacent motion for changed draw work, fallback, missing objects and image loss.
3. Compare CPU and GPU tails separately. Inspect allocation lifetime, peak and release with matching counters. Check timing boundaries and queues before attributing cost. A slow GPU pass may overlap CPU work. Discard invalid timestamp queries. A single captured frame helps locate the pass but cannot supply percentiles.

## Select a reader

If metavr is unavailable, the official [Perfetto Trace Processor](https://perfetto.dev/docs/reference/trace-processor-cli) can independently read a trusted local trace. Verify the current platform binary against the upstream manifest. With v60 explicitly choose CSV in scripted calls. Otherwise an agent shell may receive a Markdown table. Query one known track or event name and compare counts, total duration and p95 against the recording:

~~~text
trace_processor_shell query --format csv "<trace>" "SELECT COUNT(*) AS slices, SUM(dur) AS elapsed_ns, PERCENTILE(dur,95) AS p95_ns FROM slice WHERE name='D3D11 draw' AND dur>=0"
~~~

Replace the example event with the actual marker. For a Chrome Trace JSON conversion use microseconds for ts and dur and subtract a shared baseline before converting large timestamps. Perfetto SQL returns nanoseconds. Reject empty, mismatched or truncated samples. A local PC trace tests the reader only. A simulator can test input. Headset performance needs real device evidence.

For an approved [NVIDIA Skills checkout](https://github.com/NVIDIA/skills) check the scripts at the selected revision. For an existing pair of PNGs and a finalized trace use the offline operations below. Run from a trusted environment. The image tool needs NumPy, Pillow and Requests. Python isolated mode can hide the adjacent ue_profile_common module. Use a copy of the trace in a new private directory and a compatible UnrealInsights executable.

~~~text
python -E -B "<ue-run>/scripts/ue-run.py" compare --baseline control.png --current loaded.png --json
python -E -B "<ue-profile-gpu>/scripts/utrace_gpu.py" analyze sample.utrace --insights-exe "<UnrealInsights.exe>" --output-dir "<new-directory>"
~~~

Verify matching dimensions and compare a different phase as a negative control. Check status, selected time span, frame count, complete GPU events and queue names. An empty trace or a zero-duration event is insufficient evidence. The exported time span of a test map does not measure final gameplay. These operations need no live capture, remote control, changes to engine plugins or elevated profiling permissions.

- Unreal on Windows. Check the installed revision and local prerequisites of NVIDIA [ue-run](https://github.com/NVIDIA/skills/blob/main/skills/ue-run/SKILL.md) for controlled camera playback and stills, and [ue-profile-gpu](https://github.com/NVIDIA/skills/blob/main/skills/ue-profile-gpu/SKILL.md) for ProfileGPU, UTrace or Nsight Graphics evidence. Match map, camera, label and pass on both sides. Check [PIX](https://devblogs.microsoft.com/pix/documentation/) timing timelines for CPU submission and queue waits, or [Nsight Graphics](https://developer.nvidia.com/nsight-graphics) for supported GPU events and resources. Verify adapter, API and reader compatibility first. Keep each comparison on one capture path.
- Quest. Check the local [Meta XR Agentic Tools](https://github.com/meta-quest/agentic-tools) revision. With an authorized running XR Simulator, verify the runtime, drive a virtual hand through approach, pinch, hold and release, and check both eye views and input state. Look for `hz-xr-simulator-control` for simulated input and `hz-perfetto-debug` for an existing [Perfetto](https://perfetto.dev/docs/) trace. Align app and compositor events, missed deadlines and thermal intervals where available. PC simulation cannot establish headset frame pacing, tracking or comfort. Use a separate device review for those. Shared memory does not establish dedicated VRAM.

Documentation and discovery do not demonstrate local installation or a working capture. Leave unavailable readers and devices explicitly untested. No automatic installs, driver changes, device deployment or trace uploads.

## Compare supplied JSON

From the skill folder, with Python 3.11+ and its standard library, run for example:

~~~powershell
python -I -B -X utf8 scripts/compare_frames.py control.json load.json restored.json --metric gpu_ms_p95 --min-increase-percent 5
~~~

Each file is an object. This synthetic fragment illustrates the shape. One row alone is rejected.

~~~json
{
  "build_id": "test-build", "variant": "normal", "run_id": "a1",
  "trace_id": "trace-a1", "still_id": "still-a1", "warmup_frames": 300,
  "context": {
    "source": "synthetic", "scope": "offscreen", "scene": "test-room",
    "camera_route": "fixed", "frame_key": "pose-15", "seed": "1",
    "engine": "test-engine-1", "build_configuration": "release",
    "platform": "pc", "os": "test-os", "cpu": "test-cpu", "gpu": "test-gpu",
    "driver": "test-driver", "graphics_api": "test-api", "resolution": "1280x720",
    "render_scale": "1", "quality": "fixed", "frame_generation": "off",
    "sync": "uncapped", "capture_tool": "fixture-1", "capture_settings": "same-clock",
    "memory_counter": "local-resident-process", "experiment": "extra-pass"
  },
  "peak_vram_mib": 512,
  "samples": [{"index": 0, "cpu_ms": 4.0, "gpu_ms": 6.0}]
}
~~~

All context fields are labels. Record exact versions, timing boundaries, display mode and any extra conditions inside context, identical across runs. Use `source` of `synthetic` or `recorded`, and `scope` of `player`, `editor`, `offscreen`, `simulator` or `device`. Identify one build by digest. Give each run and trace a unique ID. Use the same variant for the two controls and a different one for the loaded run. Indices start at zero without gaps after warmup. If a matching peak counter is unavailable, use `"memory_counter":"unavailable"` and `"peak_vram_mib":null` throughout and leave memory unverified.

Choose `cpu_ms_p95`, `cpu_ms_p99`, `gpu_ms_p95`, `gpu_ms_p99` (inclusive linear interpolation) or `peak_vram_mib`. The output gives signed absolute and percentage changes. Exit 0 requires the chosen increase against both controls with absolute control drift below that same threshold. Exit 1 means mismatched inputs, unstable control or missing slowdown. Exit 2 means invalid evidence. A detected slowdown demonstrates sensitivity for the declared metric only. Review all channels and the actual frames separately before making any quality or performance claim.
