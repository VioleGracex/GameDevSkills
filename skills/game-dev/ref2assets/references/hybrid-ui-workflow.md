# Hybrid UI Workflow: Procedural 9-Slice JS + AI Image Generation

Why and how to blend procedural JavaScript 9-slicing with AI generative art to create production-grade game UI.

---

## 1. The Core UI Dilemma in Game Development

| Feature | Raw AI Image Generation | Procedural JavaScript 9-Slice (UI Shape Studio) |
|---|---|---|
| **Corner Symmetry** | Fails (corners warp, asymmetric radii) | **100% Mathematically Exact** |
| **Edge Scalability** | Unusable (stretches and blurs when scaled) | **Infinite 9-Slice Stretch** with zero distortion |
| **Resolution Independence** | Fixed pixel dimensions | Scales to any aspect ratio or panel resolution |
| **Color Theming** | Baked, permanent colors | **Base-White (`#FFFFFF`)**: Tintable to any hex token at runtime |
| **Engine Metadata** | None (requires manual slicing in Editor) | **Auto-Calculates Unity `.meta` borders** `[L, B, R, T]` |
| **Artistic Character** | Rich painterly textures, filigree, mood | Pure geometric vector forms |

---

## 2. The Hybrid Solution: Best of Both Worlds

`ref2assets` bridges the gap by separating UI into **Scalable Structural Containers** and **Artistic Focal Points**:

### Pattern 1: Procedural Shape + Palette Tinting (Fastest & Cleanest)
1. Deconstruct the panel/button in the reference:
   - Identify corner radius (e.g. 14px), stroke width (3px), and shape algorithm (`RoundedRectangle`, `BeveledRectangle`, `Pill`, `Shield`).
2. Run `js_9slice_bridge.js` to create a crisp, base-white 9-slice PNG.
3. Extract dominant hex color tokens from the reference using `study.py` (e.g. Primary Navy `#0F172A`, Accent Gold `#EAB308`).
4. In Unity or Unreal, set the UI element to `Sliced` and assign the color token to `Image.color` or Slate Tint.

### Pattern 2: Procedural Frame + AI Center Texture / Emblem
1. The border container is generated via `js_9slice_bridge.js` (guaranteeing crisp borders and 9-slice scalability).
2. The inner content (e.g. fantasy parchment texture, ornate dragon crest, futuristic holographic pattern) is generated with AI.
3. The AI texture is nested inside the 9-sliced container in the game engine as a child layer with opacity.

### Pattern 3: Ornate AI Corners + 9-Sliced Stretch Rails
1. For elaborate fantasy/gothic frames with sculpted gargoyles or intricate filigree on the four corners:
2. Generate the corner ornament sheet with AI on transparent background.
3. Slice the corners with `slice.py`.
4. Generate the modular connecting horizontal and vertical rail strips using the procedural 9-slice engine.
