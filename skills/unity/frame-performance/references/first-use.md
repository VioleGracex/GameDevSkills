# First appearance, pipeline creation and playback

Separate shader compilation, pipeline state creation, lazy driver work, resource upload, first submitted draw, completion and first presentation. A short graphics queue interval can coexist with a long CPU stall. A successful precreation request does not prove that the first draw has no remaining work.

1. Use identical precompiled shader bytes, root signature, format, buffers and draw. Verify adapter ID and driver. Keep the system's shader cache intact. A new process is a fresh application, not proof of a cold driver.
2. In A create the pipeline on first use. In B create it during setup. In both paths measure setup, first use, time from process initialization through first completion, next identical draw and peak memory. Include pipeline creation once in the total. Do not add a nested duration to its parent.
3. Alternate independent processes A–B–B–A and B–A–A–B. Record order, sample size and outliers. Compare matched output bytes against an independently known image, fence completion and valid queue timestamps. Treat a reversed effect or large control drift as inconclusive. Small-sample percentiles are descriptive only.
4. For D3D12 distinguish [PSO creation](https://learn.microsoft.com/en-us/windows/win32/api/d3d12/nf-d3d12-id3d12device-creategraphicspipelinestate) from execution and time spent waiting on the CPU. In a real build correlate the hitch with shader variants, PSO miss or late logs, asset streaming and memory pressure.
5. Label [WARP](https://learn.microsoft.com/en-us/windows/win32/direct3darticles/directx-warp) as software. Do not combine software timestamps with GPU timings. Without an actual swap chain and measured display path do not report displayed frames or input latency.
