---
name: spine-anime-animator
description: "Anime portrait in Spine 3.8: eyes, hair, breathing, live wallpaper."
---

# Spine 2D Anime Portrait & Live Wallpaper Animator (`spine-anime-animator`)

Use this skill whenever animating character portraits, visual novel illustrations, or anime artwork into Spine 2D rigs (`.spine` / `.json`) or Live Wallpaper video loops (`.mp4` / `.gif`).

---

## 1. Architectural Mandate: Decomposition First vs. The "Melting Face" Trap

> [!CAUTION]
> **Never attempt to animate a character by assigning 2D mesh grid weights to a single flat composite body image.**
> In simple 2D mesh skinning of an intact composite illustration:
> 1. **Skin Shearing & Melting**: When head or neck bones turn, the skin outside the jaw twists unnaturally, creating a "melting face" effect.
> 2. **Tearing Contours**: Hair strands, earlobes, and collars share continuous mesh triangles with the neck and face, dragging opposite materials along when one moves.
> 3. **Occlusion Smearing**: Clothes deform when hair swings, and moving arms stretch static torso textures.

### The Correct Decomposition Standard
Before any rigging in Spine occurs, the character **MUST** be decomposed into clean, independent, layer-isolated asset passes using the base image as reference:
1. **Base Anatomy Pass (Bald Head + Clean Neck/Shoulders)**: Continuous skin without overlapping hair locks, earrings, or collars.
2. **Hair Passes (Back Hair, Bangs, Side Curls, Braids)**: Alpha-isolated hair strands with no clothing pixels baked into the edges.
3. **Clothing Passes (Sleeves, Collar, Doublet, Cloak)**: Decomposed into front and back layers so limbs can move inside sleeves.
4. **Independent Props (Books, Potions, Weapons, Staves)**: 100% extracted with fully inpainted backs and separate alpha boundaries.

---

## 2. Core Animation Techniques

### A. Expressive Eye Rigging (`@yuphi_kid` Workflow)
- **Upper/Lower Eyelid Mesh Deformation**: Bound upper lash + skin fold to a dedicated `blink_ctrl` bone. Sclera is shaded underneath on the base body while the iris and highlight scale down smoothly at the blink peak (`t=1.10s`), creating a natural curved lid closure without flat oval artifacts.
- **Dual-Eye Gaze Tracking**: `eye_L_iris` and `eye_R_iris` constrained via **Transform Constraints** (`local: true, relative: true, translateMix: 0.85`) to a single master `eye_look_target` bone for realistic saccades and looking around.
- **Eyebrow Dynamics**: Subtle `+2.0px` post-blink lift on `eyebrow_L` / `eyebrow_R`.
- **Specular Shimmer**: White catchlight dot (`eye_hi_L`, `eye_hi_R`) rendered with `additive` blend mode.

### B. Traveling Wave Hair Physics (`MamiXayah` Workflow)
- Multi-bone chains (`4–6` bones per braid, bang, or side lock) driven by phase-delayed sinusoidal rotation curves:
  $$\theta_i(t) = A_i \sin\left(\frac{2\pi (t - \phi_i)}{T}\right)$$
  where $\phi_i = i \times 0.18\text{ s}$ delay per child bone, creating natural trailing fluid motion.
- Continuous $C^1$ `smoothstep` mesh weights anchored at scalp roots.

### C. 2.5D Head Turn & Parallax
- Front facial features (`head_front_ctrl`) and back hair/ears (`head_back_ctrl`) linked with negative `translateMix` (`-0.65`):
  Moving the face slightly left shifts the back cranium right, creating genuine 3D perspective from 2D layers.

### D. Living Atmosphere & Parallax
- Counter-parallax background (`translateMix: -0.25`).
- Pulsing `additive` crepuscular light rays with 4-edge Gaussian falloff (zero rectangular clipping borders).
- Drifting bokeh/magic spore particles with gentle upward velocity.

---

## 3. Spine Pro v3.8.75 Technical Invariants

1. **CLI Binary Location**:
   `D:\3DApps\Spine Pro v3.8.75 (WIN)\Setup\Spine.com` (`Spine.exe`). The environment variable `SPINE_COM` overrides it.

2. **JSON to `.spine` Project Compilation**:
   Always delete any existing target `.spine` file before compiling (to prevent Spine CLI from appending `<SkeletonName>2`):
   ```powershell
   Remove-Item "<output.spine>" -ErrorAction SilentlyContinue
   & "D:\3DApps\Spine Pro v3.8.75 (WIN)\Setup\Spine.com" -i "<input.json>" -o "<output.spine>" -r "<SkeletonName>"
   ```

3. **JSON Schema Rules (Spine 3.8+)**:
   - `"skins"` **MUST** be a JSON list: `[ { "name": "default", "attachments": { ... } } ]`.
   - Bezier curves on keyframes **MUST** use scalar floats: `"curve": 0.25, "c3": 0.75` (never 3.7 arrays `[0.25, 0, 0.75, 1]`).
   - Weighted mesh vertices require perimeter `hull` ordering:
     `[ boneCount, boneIndex0, localX0, localY0, weight0, ... ]`
     where `(localX, localY)` is in each bone's setup-pose local coordinate space.

4. **Rendering Pipeline**:
   To render without opening Spine, use the bundled Python evaluator (`spine_renderer.py`) to render crisp 60/30 FPS `.mp4` and `.gif` files, while using `Spine.com -r` to produce the `.spine` Editor project.

---

## 4. Reusable Helper Scripts

Scripts are located in `scripts/`:
- `scripts/spine_rig_builder.py`: Python class to generate valid Spine 3.8.75 bone trees, slots, region attachments, and weighted perimeter meshes.
- `scripts/spine_renderer.py`: Standalone Spine 3.8.75 evaluator for bone timelines, Bezier curves, Transform Constraints, and Linear Blend Skinning (`LBS`) that exports `.png` keyframes, `.mp4` video loops, and `.gif` previews.

## Full description (for search)
Rig and animate 2D anime/character portraits (eyes, hair, breathing body, hands/props, parallax backgrounds, and ambient particles) into Spine Pro 3.8.75 projects (.spine, .json) and 60/30 FPS live wallpaper videos (.mp4, .gif). Combines the @yuphi_kid Spine 2D eye-rigging workflow and MamiXayah Live Wallpaper wave/depth techniques with headless Spine.com CLI compilation and standalone Python evaluation.
