---
name: depth-fighting
description: "Flicker and z-fighting: surfaces at one depth, strobing outlines, cloth clipping. Load before building or placing models, decals or ground planes."
---

# Depth fighting & gameplay flicker: stop geometry overlap, shader strobing and cloth clipping

**What causes flicker.** Most gameplay flicker falls into one of three buckets:
1. **Mesh / placement depth fighting (z-fighting):** Two same-facing surfaces overlap on screen within depth-buffer precision (< **2 cm** in game cm from a 20–45 m camera).
2. **Engine / shader / shadow strobing:** First-derivative depth outlines firing on slopes, per-frame directional sun rotation crawling CSM texels, TSR+sharpen ghosting ink lines/foliage, small `NearClipPlane` ruining far depth precision, point light jitter crossing cel stops, or decals fighting each other / smearing onto meshes.
3. **Worn cloth / belt clipping in motion:** Garments solidified inward, cleared only in XY radial coordinates, or skinned with partial weights (e.g. hips-only) that cave into the torso/hips during `Walk`, `Run`, `Wake` or `Death`.

Past cases caught in `ExampleGame`: bell roof ribs & gables (`SM_BellArch`), chest planks/locks/coins/hinge leaves (`SM_ChestBody`), stacked ledger blocks & thin loose paper sheets (`SM_PaperCrate`), altar corner pilasters/runner/sun medallion (`SM_ShrineAltar`), coal embers & collar sleeves (`SM_Brazier`), den mound double disc + parallel straws (`SM_DenBed`), `M_PP_Cel` first-derivative slope strobing, `Sun->SetActorRotation` in `Tick`, brazier point-light `Sin` intensity flicker on marble, `NearClipPlane` depth precision, runtime decals missing `SortOrder` / `SetReceivesDecals(false)`, and cyclops loincloth/belt back clipping (`Cyclops.blend`).

---

## 1. Rules when modelling props (Blender / Python)
1. **Trims, ribs, studs, bands, locks and panels sit proud of their surface by at least 2 cm in game**, measured along the surface **normal**, never along world Z. On a rotated part, offset by `normal * (half thickness + gap)`.
2. **Never end two parts flush.** Inset or overhang ends by at least 2 cm (flush ribs, gables, runners or planks z-fight along their shared faces and caps).
3. **Never stack discs or leave hidden caps 0–1 cm inside/under another block.** Build stepped mounds/bases (`SM_DenBed`) as one continuous `lathe` profile instead of overlapping `cyl` pads; sink inner ends by `>= 3 cm` or drop internal caps (`cap=False`) when another block sleeves over them.
4. **Build paper/scroll stacks as solids, not razor-thin stacked sheets.** Loose top papers/folios should be `>= 3 cm` thick and tilted clear; scrolled bands/ribbons should be cleanly segmented along the cylinder axis (`paper | ribbon | paper`) instead of wrapping a second snug cylinder around the full tube.
5. **Space loose ground strips / foliage blades against parallel flicker.** Give loose straw/grass blades random axial roll so flat faces never lie parallel, keep nearly collinear strips separated (`>= 7 cm` height clearance), and keep walkable ground flowers low/sparse enough that feet do not clip/strobe through them.

## 2. Rules for rigged garments, loincloths & belts (Blender / Python)
1. **Verify outward winding before `Solidify(offset=+1.0)`.** An inverted ring/belt extrudes *inward* into the body or under-skirt. Always recalculate/verify face normals point outward from the mesh center before applying positive-offset solidify.
2. **Clear against a torso/hip BVH excluding arms (`torso_bvh`).** Never measure garment clearance only by cylindrical radius in XY (fails on sloped torsos/hips), and exclude hanging arms from the body BVH so bind-pose arms do not skew torso/hip normal checks.
3. **Transfer full spine/hip/thigh skinning weights from `Body`.** Use `DATA_TRANSFER` (`POLYINTERP_NEAREST`) from the body mesh retaining `Body`, `Hips`, `Abdomen`, `Torso`, `UpperLeg.L` and `UpperLeg.R` (with gentle smoothing, e.g. `factor 0.25–0.45`). Never hand-code hip-only weights or strip `Body`/`UpperLeg` groups from waistbands/skirts—otherwise forward leans, strides, wake-ups and falls drive the spine and thighs straight through the back of the garment.

## 3. Rules when placing & rendering in Unreal Engine (C++ / Shaders / `DefaultEngine.ini`)
1. **Cel-shader depth outlines (`M_PP_Cel` / SceneDepth):**
   - Use a **2nd-derivative Laplacian** depth discontinuity (`abs(dL + dR - 2.0 * d) / max(d, 1.0)` in X and Y) rather than 1st-derivative `abs(dn - d) / d`. First-derivative depth is non-zero on every sloped roof, staircase, hill and grazing floor, causing whole-frame strobing as the camera moves.
   - Outline the silhouette of the whole object as one line, 2 to 4 px at 1080p. Normal-based edges must not fire on bevels (double thin lines), and carvings under about 10 cm proud get their outline painted into the model, or it breaks into dashes (ExampleGame wall carvings, 23 Dec). Full rule: `_reference/rules/ART_STYLE.md`, "Outlines".
   - Use a gentle toon-band shoulder (`smoothstep(0.40, 0.60, frac(x))`) so curved/lit faces do not flicker across razor-sharp stops.
2. **Depth buffer precision (`Config/DefaultEngine.ini`):**
   - For top-down / isometric / strategy cameras that stay several metres away from geometry, set `NearClipPlane=50.0` under `[/Script/Engine.Engine]` (UE's default `10.0` wastes ~80% of far depth precision). *(First-person games keep a small near-clip so viewmodel arms do not clip.)*
3. **Anti-aliasing, sharpen and shadow-map size (`Config/DefaultEngine.ini`):** follow `_reference/rules/FLICKER_PREVENTION.md`.
   - Default is TSR (`r.AntiAliasingMethod=4`, `r.TSR.History.ScreenPercentage=200`, `r.Tonemapper.Sharpen=0`). FXAA has no frame memory: sub-pixel far borders and ink lines crawl while the camera moves (ExampleGame review round 3; a pan test measured 2.8% popping pixels with FXAA, 0.75% with TSR, in true camera motion). Ink and outline post-process passes go before TSR (`BL_SceneColorBeforeDOF`).
   - Pin shadow-map size (`r.Shadow.MinResolution` = `r.Shadow.MaxResolution` = 2048), or spotlight shadow edges swim as the camera moves.
   - Prove flicker fixes with a camera pan (`_tools/shimmer/pan_flicker.py`), never a still camera alone.
4. **CSM shadow stability (`DirectionalLight`):**
   - Never rotate the shadow-casting `Sun` every frame in `Tick()`. Continuous directional light rotation shifts Cascaded Shadow Map texels across slopes and cel steps every frame. Shift sun **color and intensity** instead, keep angle static, and set `ShadowBias` (`~0.5`) / `ShadowSlopeBias` (`~0.8`).
5. **Point/spot lights near cel-shaded geometry:**
   - Do not modulate light intensity with `Sin`/`PerlinNoise`/`FRand` in `Tick()` near pale stone, marble, or white floors—even 2–3% oscillation strobes nearby surfaces across cel stops.
6. **Decals, SortOrder & `SetReceivesDecals(false)`:**
   - Ground marks, rings and FX circles are projected decals (`UDecalComponent`), never flat planes on terrain (`0.5–1 cm` off walls for wall decals).
   - Assign an explicit distinct `SortOrder` to every runtime decal layer (e.g. `Objective=1`, `CombatRing=2`, `OrderPin=3`, `SelectionRing=4`).
   - Call `SetReceivesDecals(false)` on character skeletal meshes (`GetMesh()`), scattered props and foliage `UInstancedStaticMeshComponent` batches so terrain rings do not project onto boots, hems or grass.
   - Lift non-decal flat ground props (`rug`, `board`, `pad`) `1–2 cm` above the highest ground point under their footprint, and enforce `QA-VIOLATION prop-overlap`.

---

## 4. The Checkers (run on every exported model and Unreal project)

### A. 3D Mesh & Animated Clip Checker (`zfight_check.py`)
```
python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- "D:/steam/steamapps/common/Blender/blender.exe" -b --factory-startup -P D:/UnrealProjects/_tools/zfight/zfight_check.py -- <file-or-folder> --height-cm <in-game height>
```
- Accepts `.fbx .glb .gltf .obj .blend` (folders walked recursively). Exit code `1` when any finding exceeds thresholds.
- `--height-cm` scales measurements to game cm (`TargetH`); without it `--unit-cm 100` (metres) is assumed.
- Defaults: `--min-gap-cm 2.0`, `--min-area-cm2 80.0` (catches trims, sheets, ribbons, embers, medallions while skipping micro-bevels and skipping 2-hop continuous bevel/crease neighbours).
- **Flush parts (7 Dec):** faces under `--min-area-cm2` are still reported (`FLUSH-PARTS`) when they sit flush (gap < `--coplanar-gap-cm 0.1`, area >= `--coplanar-area-cm2 4`) against a face of a different loose part. That is a frame built from separate boxes whose corners share a face (ExampleGame counter frame flickered at 36 cm2 corners). Cure: build the frame as ONE model (union/boolean the parts), or stop every piece short of the face it meets (posts full height, rails between them). Ground undersides are skipped.
- Samples face centers plus mid-inset corner points (`0.55`) so edge/corner overlaps of smaller parts against large slabs are caught.
- Pass **`--check-clips`** (optionally `--actions Idle,Walk,Run,Wake,Death` and `--frame-step 4`, or `0` for start/mid/end keyframes) on rigged `.blend`/`.glb` files to check deformed poses in motion.
- Inside a Blender build script, before export:
  ```python
  sys.path.insert(0, "D:/UnrealProjects/_tools/zfight"); import zfight_check
  bad = zfight_check.check_objects(objs, height_cm=253.0)
  if bad: print("ZFIGHT", bad[:5]); sys.exit(1)
  ```

### B. Unreal Config, Shader & C++ Flicker Checker (`ue_flicker_check.py`)
```
python D:/UnrealProjects/_tools/zfight/ue_flicker_check.py D:/UnrealProjects/<Game> [--first-person] [--strict]
```
- Audits `Config/DefaultEngine.ini` (`NearClipPlane`, TSR+Sharpen vs FXAA on cel scenes), cel post-process shaders (1st-derivative depth vs Laplacian, tight cel ramps), `Tick()` sun rotations (CSM crawling), periodic light `SetIntensity` modulation, runtime `UDecalComponent` `SortOrder`, and `SetReceivesDecals(false)`.
- Exit code `1` on `[FAIL]` items (or any `[WARN]` with `--strict`).

### C. Runtime Video Scan (`film_scan.py`)
When verifying a gameplay capture MP4 for residual visual flicker:
```
python D:/UnrealProjects/_tools/film_scan.py <film.mp4> --log <game.log>
```

---

## 5. Triage loop when the user reports depth issues or flicker
1. **Run both static checks first:** `ue_flicker_check.py <GameDir>` (takes <1 s) and `zfight_check.py` on any suspect prop/character files (`--check-clips` for animated rigs).
2. **If a mesh is flagged:** offset trim along face normal (`>= 2 cm`), inset/bury internal caps, split overlapping tubes, or fix outward normals + `DATA_TRANSFER` weights on cloth; re-export and re-run `zfight_check.py` until clean.
3. **If meshes are clean (`0 findings`) and flicker persists across camera moves or the whole scene:** inspect `M_PP_Cel` (switch 1st-deriv depth to 2nd-deriv Laplacian), check `TickLight` / `Sun` rotation & `ShadowBias`, check `NearClipPlane` & AA (`FXAA` vs `TSR+Sharpen`), check `SortOrder` / `SetReceivesDecals(false)` on decals, and inspect problem timestamps via `film_scan.py` + `read_file` on real gameplay frames.

**Walls, floors, roofs, window frames, stairs:** decide first which part runs on and which stops (`machines-and-buildings` skill, table 3). That removes most flicker before it is built.

## Full description (for search)
Load before building, exporting or placing any model, prop, decal, ground plane, cel shader, light rig or worn garment in any game in this folder. Holds the geometry, shader, engine-config and character-cloth rules plus the checkers (`zfight_check.py`, `ue_flicker_check.py`) that stop depth fighting, whole-screen flicker, outline strobing and cloth clipping.
