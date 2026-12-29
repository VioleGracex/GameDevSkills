---
name: depth-fighting
description: "Flicker and z-fighting: surfaces at one depth, strobing outlines, cloth clipping. Load before building or placing models, decals or ground planes."
---

# Depth fighting and flicker (Unity)

**Read first:** `D:/UnrealProjects/.claude/skills/depth-fighting/SKILL.md`, sections 1 (modelling props), 2 (rigged garments), 4A (mesh and clip checker) and 5 (triage). They apply as written. Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.
This file replaces its section 3 and checker B, which are Unreal only.

## Unity settings (URP)
1. **Camera near plane:** as large as the game allows. Top-down, isometric or board cameras: 1 m or more. Third person: 0.1 to 0.3. First person: 0.03 to 0.05, with the arms drawn by a Render Objects feature on their own layer. Far plane no further than what is seen.
2. **Anti-aliasing:** TAA on the camera (Post Processing on, MSAA off in the URP asset, Sharpen 0 to 0.2) for detailed 3D scenes; MSAA 4x for simple scenes and for pixel-exact or UI-heavy ones. FXAA alone lets thin lines crawl when the camera moves. TAA does not run with stacked (overlay) cameras, and it needs motion vectors: a custom vertex shader without a motion vector pass ghosts.
3. **Outlines and toon effects:** a Full Screen Pass Renderer Feature injected **before** post processing, so TAA smooths it. Depth edges use the second difference (`abs(l + r - 2 * c) / c`), never the first: the first one fires on every slope. Bands use a soft step (`smoothstep(0.4, 0.6, x)`), never a hard cut.
4. **Shadows (URP asset):** set Max Distance to what the player sees, not more (30 to 80 m for third person); 2 to 4 cascades with a border; map 2048 or 4096; Depth Bias and Normal Bias near 1. Stripes on lit faces: raise Normal Bias a little. A shadow that starts away from the foot: lower it. Per-light bias overrides are the last choice.
5. **Sun:** never rotate the shadow-casting light every frame. Change its colour and intensity, or turn it in rare steps behind a dip.
6. **Lights:** no per-frame `Random` or `Sin` on intensity near pale surfaces; flicker under 5 times a second and under 5%.
7. **Ground marks are decals:** URP Decal Renderer Feature with a Decal Projector, a set Draw Order (Sorting Priority) per kind, and Rendering Layers so marks don't climb onto characters and props. No flat quad on the ground. Where a quad can't be avoided: 1 to 2 cm above the ground, plus `Offset -1, -1` in its shader.
8. **Transparent things:** two transparent surfaces at one depth swap order while the camera moves. Give each a Sorting Priority, or use Alpha Clipping (opaque). Leaves: Alpha Clipping, with "Preserve Coverage" on in the texture import so they don't thin out far away.
9. **LODs:** Fade Mode Cross Fade with Animate Cross-fading, or a switch distance where the change can't be seen.
10. **Static batching and GPU Resident Drawer** never fix or cause overlap: two copies of one prop at one place still flicker. Search for duplicates (same mesh, same position).

## Checks
- **Mesh, before export (Blender):** section 4A of the shared skill, with `--game <Project>` for the gate. FBX and .blend both work; without `--height-cm` it assumes 1 unit = 1 m, which is right for Unity.
- **In the game:** record a slow camera pan with the Unity Recorder or your own frame capture, never a still, then `python D:/UnrealProjects/_tools/film_scan.py <film.mp4>` and `D:/UnrealProjects/_tools/shimmer/` (engine neutral).
- **No Unity project scanner exists** for points 1 to 10: go through the list by hand and say so in the report.

## Full description (for search)
Load before building, exporting or placing any model, prop, decal, ground plane, toon shader, light setup or worn garment in a 3D Unity project, and whenever something flickers, shimmers, strobes or z-fights. Holds the geometry and clothing rules, the Unity (URP) settings that stop flicker, and the mesh checker that finds faces too close together before export.
