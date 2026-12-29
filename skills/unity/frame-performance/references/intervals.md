# Find the worst interval before investigating its cause

Use one unmodified, ordered CSV series per run, segment and channel. For normalized exports retain the original, record conversion and keep the original consecutive sample IDs. Do not renumber missing frames. Required columns default to index (nonnegative, consecutive integer) and frame_ms (finite, strictly positive). The first index can be nonzero. A gap, repeated ID, blank row, invalid timing or duplicate header is an error. Each row represents a measured duration, not a timestamp or a rolling average.

From this skill folder, Python 3.11+:

~~~text
python -I -B scripts/intervals.py trace.csv --scope operation --budget-ms 2
python -I -B scripts/intervals.py gpu.csv --scope gpu-pass --index seq --column elapsed_us --unit us --budget-ms 8
~~~

Choose operation, gpu-pass, application or display from capture provenance. The script does not authenticate that declaration. Do not mix application and generated frames. For cadence, derive the interval budget as 1000 / target Hz. A subsystem budget must be explicit. Example thresholds are illustrative. Never reinterpret an offscreen camera readback as gameplay FPS.

Output uses nearest rank ceil(q × N / 100) and first occurrence for ties. A sample exactly at budget is within it. A burst is an uninterrupted series strictly over budget. The maximum can be outside the longest burst. Inspect those two locations and their neighbors on the original timeline. Exit 0 means the series was read, even when over budget. Exit 2 means invalid input. No causal inference, dropped-frame count or quality verdict is calculated. For a comparison repeat the command per run with the same unit, scope and threshold, check the matched build context and keep reference captures.

## Device checks

- [PresentMon](https://github.com/GameTechDev/PresentMon/blob/main/README-ConsoleApplication.md): identify the process, swap chain, schema, timestamp basis and excluded dropped frames. Display intervals and input latency have distinct meanings.
- [Android Performance Analyzer](https://developer.android.com/android-performance-analyzer/view/data): read scheduling, frequency and GPU tracks where supported. Compare sustained and cold sections with [thermal state](https://developer.android.com/games/optimize/adpf?authuser=1). Missing counters are unknown.
- [Metal](https://developer.apple.com/videos/play/wwdc2020/10605/): Instruments System Trace for time and missed frames, Metal Debugger for a selected frame. Document device and capture overhead.
- [Quest](https://developers.meta.com/vr/documentation/unreal/ts-ovrstats/): APP T is in microseconds. STALE, application delivery and compositor cadence are distinct. A sampled or aggregated OVR reading is not a per-frame sequence. Use the script only with continuous indexed samples at the declared granularity.
- [Steam Deck](https://partner.steamgames.com/doc/steamhardware/steamdeck/faq): verify the actual OS, power target, refresh and native or Proton path. A desktop window at the same resolution cannot supply these results.
- [Xbox PIX](https://learn.microsoft.com/en-us/xbox/sustainability/developer-tools/developer-tool-pix-guide) uses authorized console hardware and tooling. For other consoles follow partner documentation. Preserve confidential artifacts outside shared outputs.
