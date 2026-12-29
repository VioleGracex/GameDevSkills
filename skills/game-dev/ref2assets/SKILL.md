---
name: ref2assets
description: "One reference picture into a full 2D and UI asset pack."
---

# ref2assets: Reference → Production-Ready Game Asset Pack

You turn a visual reference into a **complete, engine-ready asset pack** for Unity or Unreal. 

Instead of jumping straight into full gameplay code, `ref2assets` **meets in the middle**: it deconstructs the reference into discrete game assets, utilizing a **hybrid synthesis of procedural JavaScript 9-slicing and AI image generation**.

---

## The Hybrid Art Philosophy

| Problem | Solution in `ref2assets` |
|---|---|
| **AI UI is Unsliceable**: AI generates asymmetric, warped boxes with baked text. | **Procedural JS 9-Slice**: UI Shape Studio (`js_9slice_bridge.js`) creates mathematically crisp, base-white 9-slice containers with auto-calculated Unity `.meta` borders. |
| **Color Rigidity**: AI bakes permanent, inconsistent color tones. | **Runtime Color Tokens**: Procedural UI containers are exported base-white, ready to be tinted dynamically via palette hex tokens. |
| **Black/White Edge Halos**: Alpha cutout leaves dark or pale fringe pixels. | **Alpha Edge Bleeding**: `prep_texture.py` bleeds border colors into transparent pixels. |
| **Character Puppetry**: Rigid whole-sprite puppets look cheap. | **Deconstructed Part Sheets**: AI generates articulated limbs, sliced into separate components for cut-out rigs via `slice.py`. |

---

## The 5-Phase Pipeline

### Phase 0: Study & Palette Decomposition
Analyze the reference image using the analysis tools:
```bash
python <skill>/scripts/study.py probe <reference_file>
python <skill>/scripts/study.py image <reference_file> --out study/
```
1. **Extract Dominant Hex Palette**:
   - Primary Background, Key Lit Surface, Shadow Ambient, Accent / Interactive color.
2. **Identify UI Shape Grammar**:
   - Corner radius (sharp, rounded, pill, chamfered), border stroke width, and panel hierarchy.
3. **Formulate Style Bible**:
   - Shading model, line weight, fixed light direction sentence.

---

### Phase 1: Procedural 9-Slice UI Generation (JavaScript Engine)
For all frames, buttons, health bars, inventory slots, and HUD elements:

Run `js_9slice_bridge.js` to produce base-white, infinitely scalable 9-slice PNGs with calculated borders:
```bash
# 1. Main Dialogue or Menu Panel
node <skill>/scripts/js_9slice_bridge.js create-panel --width 256 --height 160 --radius 18 --stroke 4 --mode Filled --out "Assets/Ref2Game/Art/UI/panel_main.png"

# 2. Interactive Button
node <skill>/scripts/js_9slice_bridge.js create-button --width 180 --height 60 --radius 14 --stroke 3 --out "Assets/Ref2Game/Art/UI/btn_action.png"

# 3. Health / Resource Bar Frame
node <skill>/scripts/js_9slice_bridge.js create-bar --width 240 --height 28 --radius 6 --out "Assets/Ref2Game/Art/UI/bar_health.png"

# 4. Item / Equipment Slot Card
node <skill>/scripts/js_9slice_bridge.js create-slot --size 80 --radius 10 --stroke 2 --out "Assets/Ref2Game/Art/UI/slot_item.png"

# 5. Icons from 4,750+ Presets
node <skill>/scripts/js_9slice_bridge.js find-icon "sword" --out "Assets/Ref2Game/Art/UI/icon_sword.png"
```
*Result*: Every generated UI container has its exact Unity `.meta` border `{x: L, y: B, z: R, w: T}` automatically written! In Unity, set `Image.type = Image.Type.Sliced` and apply the reference's color tokens to `Image.color`.

---

### Phase 2: Generative AI Scenery, Props & Character Parts
For organic, illustrative, and character elements:

1. **Parallax Environment Bands**:
   - Sky backdrop, distant mountains, midground architecture, and foreground framing layers.
2. **Character Cutout Part Sheets**:
   - Generate character sheets on transparent backgrounds with wide gutters between limbs:
     - `Torso`, `Head`, `UpperArm`, `Forearm`, `UpperLeg`, `LowerLeg`, `Weapon`.
3. **World Props & Collectibles**:
   - Chests, barrels, lanterns, foliage, and gems.

---

### Phase 3: Slicing & Edge Finishing
1. **Slice Multi-Asset Sheets**:
   ```bash
   python <skill>/scripts/slice.py <sheet_png> torso,head,arm_near,arm_far,leg_near,leg_far --out "Assets/Ref2Game/Art/Sprites/"
   ```
2. **Bleed Alpha Edges & Write Metadata**:
   ```bash
   python <skill>/scripts/prep_texture.py <asset_png> --bleed 4 --ppu 16 --unity-meta
   ```
   *Result*: Zero dark/white halo fringes around sprites when rendered in Unity or Unreal.

---

### Phase 4: Manifest & Visual Gallery Compilation
Compile the entire asset collection into a structured catalog:
```bash
python <skill>/scripts/pack_manifest.py "Assets/Ref2Game/Art/" --title "Project Assets Pack"
```
*Outputs*:
- `assets_manifest.json`: Machine-readable specification with widths, heights, 9-slice borders, PPU, and asset categories.
- `asset_pack_gallery.html`: An interactive HTML gallery previewing every asset on a checkerboard background with dimensions and 9-slice badges.

---

### Phase 5: Handoff & Next Steps

Once the assets are created and approved:
1. **Direct Use**: The user can use the assets immediately in their UI canvas, tilemaps, or actor prefabs.
2. **Bridge to `ref2game`**: If the user wants to assemble the assets into an alive, playable slice with player movement, camera follow, and cutout rigs, invoke `/ref2game` pointing to the generated asset directory!

---

## References & Companion Guides

- [`references/hybrid-ui-workflow.md`](references/hybrid-ui-workflow.md): In-depth guide to mixing procedural 9-slice JS with AI art.
- [`references/asset-classes.md`](references/asset-classes.md): Detailed breakdown of the 5 game asset categories.
- [`references/nine-slice-math.md`](references/nine-slice-math.md): Border formulas for Unity (`spriteBorder`) and Unreal (`Margin`).

## Full description (for search)
Turn any reference image (screenshot, concept art, mockup, mood board) into a complete, engine-ready 2D & UI asset pack for Unity or Unreal. Meets in the middle before game coding by synthesizing procedural JavaScript 9-slicing (UI Shape Studio) for crisp, scalable UI containers with AI image generation for scenery, props, and articulated character part sheets. Auto-calculates 9-slice borders, bleeds alpha edges, writes Unity .meta files, and generates an asset manifest and visual HTML gallery. Use when the user wants to generate assets, UI packs, sprite sheets, or prepare game art from a reference first.
