---
name: graphics-triage
description: "Wrong shaders, reflections, shadows, HDR, GPU crashes: which graphics check to run."
---

# Graphics triage

For engine and hardware cross-checks see [where the savings went](references/pass-cost.md). Distinguish fewer draw calls from lower GPU time and higher end-to-end throughput.

For moving LOD, occlusion and instancing comparisons follow [route visibility](references/route-visibility.md) and use the [aligned raw frame checker](scripts/compare_route.py). Require a known failure control before accepting visibility.

For optimization on Unity, Unreal, Godot, Roblox, WebGL or native builds follow [controlled engine experiments](references/optimization.md). Use it to compare LOD, culling, instancing, skinned characters, materials, shader stutter, upscaling or frame generation. Identify the constrained stage before proposing a change.

For platform quality choices, effective pipeline settings and lighting bakes, use [render-settings](../render-settings/SKILL.md).

Preserve the quality-level pipeline asset when replacing it with a temporary copy. Verify it again before building or the player may strip shaders needed for the real pipeline. Check the active Windows output, application HDR availability and actual HDR activation separately. Compare the swap chain format with the intended output. Do not equate an HDR-capable monitor or an FP16 render buffer with an HDR presentation. Reject all-zero GPU timing channels. For matched D3D11 query evidence see tests/frame_lab in the Studio Kit source.

Record the build, API, adapter, driver, renderer, workload, resolution, scaling and AA mode, temporal history, capture route and whether frames were generated. Use the same camera, pose, exposure and seed for the comparison. Confirm that the feature actually ran and that no fallback silently removed work.

- For a visual defect locate the first divergent pass using frame events, appropriate color, depth, normals, vectors or object IDs. Inspect material inputs and the original frame. Repeat before, during and after a camera cut. Verify HDR buffer precision separately from display output.
- For timing, trace the dependency that delays presentation. Separate Update, simulation, render submission, GPU work, copy queues, memory pressure, pipeline compilation and waits. Avoid adding overlapping durations. Use frame-performance with comparable reports where available.
- For a hang use only a permitted local diagnostic copy. On Windows choose PIX Timing for .wpix when timing is requested, DxDmp for a DirectX GPU dump and Nsight Graphics for supported captures. Check the installed documentation and catalog before use. Native and Workflow profiles have different protocols. Use an analysis-only session and preserve source traces. Never change drivers, clocks, power limits or launch capture of another app by default.

For an intentional slowdown in one build use the [paired frame and trace protocol](references/controlled-load.md) and [offline comparator](scripts/compare_frames.py). For existing Unity scanner summaries or comparisons between builds use frame-performance. Keep hardware, simulator, offscreen and synthetic evidence separate.

Test one reversible change against identical conditions. Report quality loss, rendering errors, unsupported hardware, insufficient samples and missing channels as such. A pass in a headless lab does not certify displayed FPS, latency, UI overlays or a target device.

## Full description (for search)
Диагностика шейдеров, отражений, теней, HDR, DLSS, артефактов и причин сбоев GPU. Select a graphics investigation for matched frames, controlled GPU/VRAM regressions, Unreal and Quest traces or graphics dumps.
