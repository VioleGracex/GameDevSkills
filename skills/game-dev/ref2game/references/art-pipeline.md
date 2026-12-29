# Art Direction & AI Asset Pipeline

How to generate, clean, and integrate art that looks like a shipped game, not "AI slop".

---

## 1. Core Rule: Raw Paint vs Engine Systems

The image model generates **raw paint**. The game engine enforces all **system rules**:

| Generate with Image Model | Implement in Engine Code / Shaders |
|---|---|
| Painted depth bands: sky, far, mid, near | Parallax scrolling, fog, depth haze, color grading |
| Platform, terrain, and prop modules | Collider geometry, contact shadows, wind sway, tiling |
| Characters as **part sheets** (torso, limbs, head) | Rigs, joint hierarchies, walk cycles, squash/stretch |
| Interactables, collectibles, HUD icons | Glows, pulses, pickup arcs, counter text |

### Never Bake Into Generated Images:
- **Glow or bloom** (doubles engine post-processing and ruins alpha edges).
- **Cast shadows** (breaks dynamic movement across terrain).
- **Motion blur** (blurs dynamic poses).
- **Baked text or numbers** (looks AI-generated and cannot update dynamically).
- **Particles or sparks** (freezes what must move).

---

## 2. The Style Bible (`art/style_bible.txt`)

Generated from the reference analysis (`study.py`), the Style Bible is prepended **verbatim** to every image generation prompt:
1. **Style Family**: (e.g. 16-bit pixel art, hand-painted gouache, flat cel-shaded vector, dark fantasy ink).
2. **Shading Model**: Number of tone bands, terminator softness, presence of gradients.
3. **Palette Temperature**: Color of highlights vs color of shadow ambient fill.
4. **Line Treatment**: Line weight (in pixels), line color (black or dark-tinted), where outlines are applied (actors vs background).
5. **Fixed Light Sentence**: One invariant sentence defining key light direction (e.g., *"Lit from top-left at 45 degrees, warm amber key light, cool navy shadow fill, no cast shadows."*).
6. **Projection**: Exact camera angle (strict 2D side view, 3/4 top-down, or 2:1 isometric).
7. **Exclusions**: *"No text, no watermarks, no logos, no baked glows, isolated on clean background."*

---

## 3. Slop Signals and Their Solutions

| Slop Tell | Why It Breaks Immersion | Immediate Fix |
|---|---|---|
| **Micro-detail everywhere** | No visual resting areas; feels noisy | Request big quiet shapes. Blur and haze distant layers in-engine. |
| **Conflicting light directions** | The #1 giveaway of uncurated AI art | Enforce the exact same fixed light sentence on every prompt. |
| **Plastic 3D render sheen** | AI model default bias | Explicitly specify the medium (e.g. "matte oil painting", "hand-drawn ink") and forbid "glossy 3D". |
| **Black/white edge halos** | Alpha blending sampling uncolored border pixels | Run `scripts/prep_texture.py <file> --bleed 4` to bleed edge colors into transparency. |
| **Mismatched pixel scales (Mixels)** | Inconsistent texel density | Standardize PPU (Pixels Per Unit) across all sprites and snap positions. |
| **Static whole-sprite bobbing** | Cheap placeholder puppet motion | Slice into articulated limbs and drive with `Ref2GameCutoutRig`. |

---

## 4. Slicing Sheets into Assets

When generating sheets of props or character parts:
1. Generate with wide transparent gutters between items.
2. Run `scripts/slice.py SHEET.png [name1,name2,...] --out Assets/Ref2Game/Art/Sprites/`
3. Run `scripts/prep_texture.py` on each output to bleed borders and write Unity/Unreal metadata.
