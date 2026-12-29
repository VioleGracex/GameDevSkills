# Quality Assurance, In-Engine Verification & Critics

An author judging their own work easily misses what a player notices immediately. The bar for `ref2game` is that the user is **never the first to notice a defect that a check could find**.

---

## 1. The Shipped Polish Checklist

Before declaring any game slice complete, verify against all 11 criteria:

1. **Uniform Rendering Family**: Pipeline matches the reference style (true low-res pixel art vs HD painterly vs cel-shaded). No sprites are blurrier or blockier than the reference.
2. **Consistent Texel Density**: Every sprite in a layer renders at identical Pixels-Per-Unit (no "mixels" where one asset has larger visible pixels than another).
3. **Unified Light Direction**: Every piece respects the Style Bible's key light angle. No props lit from the left while characters are lit from the right.
4. **Professional HUD**: UI text never overlaps boundaries at maximum numbers/strings. Clear font hierarchy, proper padding, and high contrast against background art.
5. **Anchored FX Emitters**: Particles (dust, muzzle flash, sparks) emit from exact joint sockets or contact points, never from arbitrary world coordinates.
6. **Limb Articulation**: Walk cycles alternate limbs with grounded foot-plants. Far limbs sit behind and are tinted with ambient shadow. No whole-sprite rotating or bobbing.
7. **Grounding & Shadows**: Every character and standing prop has an ambient contact shadow grounded on the floor. Nothing floats disconnectedly.
8. **No AI Artifacts**: No garbled pseudo-text, melted fingers, asymmetric eyes, or halo borders.
9. **No Developer Tells**: No default magenta missing-texture shaders, wireframe gizmos, or unstyled debug text visible to the player.
10. **State Readability**: Hit reactions, death, low health, and interactive prompts are immediately distinguishable.
11. **Layered Juice**: Impact effects are shaped and evolve over time (e.g. flash → burst → smoke particles), never single static shapes.

---

## 2. In-Engine Capture & Visual Comparison

To evaluate visual fidelity against the original reference:

### In Unity
- With Unity MCP: Call `mcp_unity_capture_game_view` or `screenshot` to grab an active frame.
- Without MCP: Run in Play mode and capture via OS screenshot or camera render texture.

### In Unreal Engine
- Run the console command `HighResShot 1` or capture active viewport.

### Running `compare.py`
Run the fidelity comparison script against the reference:
```bash
python scripts/compare.py report <reference_image> <engine_screenshot> --out cmp/
```

This generates:
- `cmp/report.json`: Quantitative scores for luminance match, palette drift, and edge density.
- `cmp/side_whole.png`: Side-by-side comparison at identical scale.
- `cmp/lowfreq.png`: Low-frequency lighting balance (detects over-lit or under-lit regions).
- `cmp/diff.png`: Difference heatmap highlighting layout and silhouette mismatches.

---

## 3. Subagent Fidelity Critic

When polishing, launch an independent research subagent using `invoke_subagent` to review the comparison report:
- Reviewer checks the 3 biggest differences between the reference and the engine frame.
- Reports actionable code/shader/camera adjustments back to the main thread.
