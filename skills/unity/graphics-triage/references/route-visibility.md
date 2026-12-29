# Verify visibility and instancing on a moving route

Use for suspected pop-in, edge loss, LOD instability or batching regressions. Establish a deterministic reference with the suspect optimization disabled. Include approach, partial occlusion, exit and the return. Fix tick, pose, seed, camera transform, projection, exposure, temporal history and resolution. Re-render the reference first to measure repeat noise. Keep a separate run without readback or recording for performance. Inspect GPU and CPU timing, scene counts and memory separately.

## Check the capture

From this skill folder with Python 3.11+ and NumPy installed:

~~~text
python -B scripts/compare_route.py baseline candidate --width 640 --height 360 --key camera_x --require-exact
~~~

Each directory contains a tightly packed, top-to-bottom RGBA8 stream named `frames.rgba` and UTF-8 `trace.csv` with a zero-based consecutive `index` and one or more matching route fields. Repeat `--key` for every varying route field, including tick or pose when independent of the frame index. Values compare as text. Use a single coordinate only for a deterministic one-dimensional fixture. Verify provenance, frame sizes, channel interpretation and remaining constants separately. Do not compare lossy video as ground truth.

Exit 2 means invalid evidence. With `--require-exact`, exit 1 means at least one differing byte. Otherwise exit 0 only means a report was produced. `bit_exact` ignores no pixels. Separately, `--threshold 12` counts pixels whose largest absolute RGBA channel difference exceeds 12 out of 255. This is a diagnostic display threshold, never a perceptual pass. Locate the first difference and worst qualifying frame, zoom into the inclusive bounds and review its neighbors and the reverse traversal. A changed alpha byte also counts. Identical images do not establish equal collision, sound, offscreen animation, performance or latency.

- **Occlusion.** Test an opening with an object straddling its edge. Reject a center-only test that loses a visible silhouette. Bound the full deforming object and retain uncertain cases. Check mirrors, shadows, stereo and teleports separately. The plane test in Studio Kit's D3D11 fixture applies only to its known opaque walls.
- **Instancing.** Match submitted primitive counts and require a reduction in actual calls. Compare material overrides, identifiers and transparency order. A group that is too large can defeat visibility rejection. A lower call count alone cannot establish a frame-time change.
- **LOD.** Vary the distance in both directions. Check hysteresis at rest and in movement, size in screen pixels, outline, moving specular highlights, shadow caster and skin deformation. Expect some image differences. Compare to a deliberately coarse variant. Do not optimize for triangle count alone.
- **Scaling.** Archive the internal buffers and the actual final output. If a smaller buffer is reconstructed offline, label it an image-quality simulation and account for the missing reconstruction cost. Keep vendor upscaling and generated-frame claims separate.
- **Controls.** Introduce one known bad condition on the disposable fixture. If the detector misses it, withhold acceptance. Preserve the original, rollback and retest. Compare the continuous playback and app audio where present.
