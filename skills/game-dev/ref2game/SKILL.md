---
name: ref2game
description: "One reference picture into a playable game slice."
---

# ref2game: Reference → Alive, Playable Engine Slice (Unity & Unreal)

You turn a visual reference into an **alive, playable game slice** built natively inside **Unity Engine** or **Unreal Engine**. The game slice lives directly in the user's project, with production-grade C# or Blueprints, articulated rigs, responsive controls, and reactive world systems.

---

## The Core Principles

1. **Ask, don't guess.**
   - If the camera perspective, core player interaction, or scope is ambiguous from the picture, ask once with clear multiple-choice options. Recommended choice first. Group questions into a single round.
2. **Visible progress in minutes.**
   - The scene runs on greyboxes with active player movement from the very first phase.
   - Real generated art replaces placeholders piece by piece. Never leave the user waiting without playable progress.
3. **AI paints, code rules.**
   - The image model generates raw visual assets (textures, depth bands, props, part sheets).
   - Engine code enforces all system rules: colliders, physics, sorting layers, lighting, camera framing, and game feel (`references/art-pipeline.md`).
4. **Alive means systems, not loops.**
   - Shared forces, springs, reactive foliage, hanging pendulums, event juice, and dynamic cameras.
   - A scene must never read like a static postcard (`references/gamefeel-juice.md`).
5. **Rigs, measured.**
   - Every actor gets an articulated cutout rig with authored joints and limb parts: player, enemies, NPCs, animals (`references/animation-rigs.md`).
   - Walk cycles alternate legs with grounded contact phases. Far limbs are layered behind and shaded darker.
   - **Never fake motion by bobbing or rotating a single uncut sprite.**
6. **Fidelity to the reference is the default bar.**
   - The slice must match the composition, value planes, palette, and lighting of the reference.
   - In-engine captures are verified against the reference with `scripts/compare.py` (`references/critics-qa.md`).
7. **The user is never the first to find a defect a check could find.**
   - Verify against the 11-point Polish Checklist before declaring completion.

---

## Phase 0: Engine Auto-Detection & Reference Analysis

### 1. Engine Detection
Run the detection script from the workspace directory:
```bash
python <skill>/scripts/detect_engine.py
```
- **Unity Detected**:
  - Locates `ProjectSettings/ProjectVersion.txt` and `Packages/manifest.json`.
  - Identifies render pipeline (URP / BiRP / HDRP).
  - Checks if Unity MCP server is active (`mcp_unity_*`).
- **Unreal Detected**:
  - Locates `*.uproject` and `Content/`.
  - Identifies UE version (UE5 / UE4).
- **Ambiguous / Neither**:
  - If the user explicitly stated "Unity" or "Unreal", use that engine.
  - Otherwise, prompt the user with `ask_question` to choose the target engine.

### 2. Reference Study
Analyze the reference image or video:
```bash
python <skill>/scripts/study.py probe <reference_file>
python <skill>/scripts/study.py image <reference_file> --out study/
```
- Extracts dominant color palette, luminance planes, and edge weights.
- Measures repeating tile sizes (8/16/24/32/48/64 px) if pixel art.
- Formulates `art/style_bible.txt`: shape language, shading model, palette temperature, and the **one fixed light sentence**.

### 3. Ask Once (If Underspecified)
Ask one compact question round covering:
- What the player does in this scene (primary mechanic & controls).
- Slice scope (single room/arena vs side-scrolling level).

---

## Phase 1: Project Scaffolding & Greybox Setup

### 1. Project Directory Scaffolding
- **Unity**:
  Run the scaffolding helper:
  ```bash
  python <skill>/scripts/unity_scaffold.py
  ```
  Sets up `Assets/Ref2Game/` with `Art/Sprites`, `Scripts`, `Prefabs`, `Scenes`. Copies standard C# templates:
  - `Ref2GamePlayerController2D.cs`
  - `Ref2GameCameraFollow.cs`
  - `Ref2GameJuice.cs`
  - `Ref2GameCutoutRig.cs`
  - `Ref2GameReactiveProp.cs`
- **Unreal**:
  Sets up `Content/Ref2Game/` with `Art/Sprites`, `Blueprints`, `Maps`, `Materials`, `Effects` (or run `templates/unreal/Ref2GameSetup.py`).

### 2. Instant Greybox Playable
Build the level geometry using colored placeholder blocks or primitives:
- Spawn player with responsive controls (coyote time, jump buffering, apex hang).
- Set up camera follow with forward focus lead.
- Confirm playable locomotion immediately.

---

## Phase 2: Asset Generation & Processing

### 1. Generation Plan
Decompose the reference into discrete generation jobs:
1. **Background Planes**: Sky, distant silhouette, midground structures.
2. **Playable Terrain**: Ground strips, platform caps, modular walls.
3. **Hero Actor**: Part sheet (torso, head, upper/lower arms, upper/lower legs, weapon).
4. **Enemies / NPCs**: Part sheets with matching light direction.
5. **Props & Foliage**: Bushes, trees, hanging lanterns, crates.
6. **HUD**: Heart containers, energy bar, score counters.

### 2. Prompting with Style Bible
Generate art pieces using Gemini `generate_image`, fal.ai, or user-configured tools. Always prepend `art/style_bible.txt` verbatim to enforce consistent lighting, line weight, and shading.

### 3. Slicing & Processing
For multi-item sheets:
```bash
python <skill>/scripts/slice.py <sheet_png> [name1,name2,...] --out <output_dir>
```
For every generated PNG:
```bash
python <skill>/scripts/prep_texture.py <image_png> --bleed 4 --ppu 16 --unity-meta
```
- Bleeds edge RGB into transparency to eliminate dark/white filtering halo fringes.
- Generates Unity `.meta` files configured for 2D Sprites (Point filter for pixel art, Bilinear for HD).

### 4. Integration
Replace greybox placeholders with the generated sprites/textures in the scene.

---

## Phase 3: Systems & Game Feel ("Make It Alive")

### 1. Cutout Rigging (`Ref2GameCutoutRig`)
Assemble character body parts into a transform hierarchy:
- Link leg and arm swings to movement velocity.
- Place far limbs on background sorting layers and tint 25% darker.
- Implement volume-preserving squash & stretch on jump launch and landing.

### 2. Camera & Screen Shake (`Ref2GameCameraFollow`)
- Implement forward focus lead (camera offsets ahead of the player's facing direction).
- Smooth follow using critically damped spring physics.
- Integrate trauma-based screen shake (quadratic decay of trauma via Perlin noise).

### 3. Impact Juice & Hit-Stop (`Ref2GameJuice`)
- On heavy hits or stomps: trigger 40–80ms of engine time freeze (`Time.timeScale = 0.02f`).
- Trigger camera trauma pulse (0.15 - 0.35).
- Spawn impact particles and dust bursts at contact sockets.

### 4. Reactive World Props (`Ref2GameReactiveProp`)
- Foliage & grass bend away when walked through and oscillate back via 2nd-order springs.
- Hanging lanterns and signs swing like pendulums when bumped.
- Wooden platforms dip slightly on landing.

---

## Phase 4: Verification & Fidelity Gate

### 1. Capture In-Engine Frame
- **Unity**: Call `capture_game_view` (if Unity MCP connected) or capture a high-res screenshot of the scene.
- **Unreal**: Run `HighResShot 1` or capture viewport frame.

### 2. Fidelity Analysis (`scripts/compare.py`)
Run the comparison report against the original reference:
```bash
python <skill>/scripts/compare.py report <reference_image> <engine_screenshot> --out cmp/
```
Inspect:
- `cmp/side_whole.png`: Side-by-side scale match.
- `cmp/lowfreq.png`: Value plane lighting and depth balance.
- `cmp/diff.png`: Silhouette and composition differences.

### 3. The 11-Point Shipped Polish Checklist
Verify all items before concluding:
1. Uniform rendering family (no mixed pixel resolutions / mixels).
2. Consistent texel density across all sprites on the play plane.
3. Unified light direction across actors and scenery.
4. Professional HUD with proper padding and WCAG contrast.
5. FX emitters anchored to exact joints/sockets.
6. Articulated character limbs with grounded foot planting.
7. Ambient contact shadows under all standing characters and props.
8. No AI hallucinations (garbled text, melted appendages).
9. No developer tells (missing textures, unstyled debug shapes).
10. State readability (clear hit reactions, alert states).
11. Layered juice (procedural springs, screen shake, hit-stop).

---

## References & Companion Guides

- [`references/detection.md`](references/detection.md): Detailed engine detection heuristics and directory signatures.
- [`references/engine-unity.md`](references/engine-unity.md): Unity 2D/3D architectures, sorting layers, URP, and MCP tools.
- [`references/engine-unreal.md`](references/engine-unreal.md): Unreal Engine Paper2D/PaperZD, Niagara, Blueprints, and Python automation.
- [`references/art-pipeline.md`](references/art-pipeline.md): Style Bible authoring, prompt templates, and alpha cutout processing.
- [`references/animation-rigs.md`](references/animation-rigs.md): Cutout puppetry, bone hierarchies, and foot planting.
- [`references/gamefeel-juice.md`](references/gamefeel-juice.md): Coyote time, jump buffering, camera follow, and trauma shake.
- [`references/critics-qa.md`](references/critics-qa.md): In-engine verification, `compare.py` metrics, and the polish checklist.
- [`references/genres.md`](references/genres.md): Specific blueprints for platformers, top-down action, isometric, shooters, and 3D arena slices.

## Full description (for search)
Turn a reference image (screenshot, gameplay clip, concept art, mood image) into an alive, playable game slice inside Unity Engine or Unreal Engine. Auto-detects the engine from the active project directory, extracts art direction and palette into a Style Bible, generates and processes game assets, builds responsive player controls, procedural cutout rigs, camera follow with forward focus, trauma screen shake, hit-stop, and reactive world physics. Gated by in-engine fidelity and motion verification. Use whenever the user provides an image or video reference and wants to create a playable game, level, prototype, or vertical slice in Unity or Unreal.
