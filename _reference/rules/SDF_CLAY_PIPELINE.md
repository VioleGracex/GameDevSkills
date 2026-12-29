# Procedural / SDF / claymation modelling pipeline (all agents: Claude, Gemini, Codex)

**Read this before modelling any character, creature, garment or prop by script** (signed-distance fields +
marching cubes, Blender Python, or any code-made mesh), and before judging one. It is written from the
PatchTheColossus review-2 rounds on 7 Dec 2026, where these faults cost a full day:
- a melted keeper
- a striped chest
- a "squished clay" golem
- a bucket beanie
- identical stacked stones
- a giant that looked too small in game

Reference code: `PatchTheColossus/Tools/`:
- `ptc_sdf.py`: part evaluator, per-group meshing, `post` cleanup
- `ptc_colossus2.py`: masonry, iron bands, faceted `stone()`, `gnoise`
- `ptc_keeper2.py`: `GROUPS`, soft painted features
- `ptc_gate3.py`: deterministic layout, clearance assert
- `blender/ptc_studio.py`: renders
- `blender/ptc_rig.py`: rigging with the nearest-weight fallback

Related rules:
- `3D_ASSET_QUALITY.md`: style, turnaround, rebuild rule
- `CLOTHING_MESH.md` and the `game-clothes` skill
- `_reference/CHARACTER_SCULPT_TECHNIQUE.md`: one-skin soft bodies
- the `depth-fighting` and `human-anatomy` skills

---

## 1. Order of work (each step ends in a render the person can judge)

| # | Step | Done when |
|---|------|-----------|
| 1 | **References.** Collect the person's references. Pasted images are not on disk: look in `C:\Users\<user>\Documents\ShareX\Screenshots\<yyyy-mm>\` (newest files) and copy them into `<Game>/Concept/` with names. | Every reference is a named file in `Concept/` |
| 2 | **Line art / turnaround.** `/mf-bei` turns the crops into orthographic line art or a 3D-render turnaround: front, side and back at one scale, with alignment lines. | One sheet whose views agree in height |
| 3 | **Measure.** Pick one scale (px → m) per sheet and read every block, joint and width off it. Put the numbers in one design table at the top of the script. | No size in the code is typed from memory |
| 4 | **Break down.** List the parts: body masses, each garment, each accessory, each stone or plate. **Every part group is its own mesh** (section 2). | The group list is written in the script (`GROUPS`) |
| 5 | **Build one group, render it alone** (`ONLY_BONES=chest`, `parts/<group>.ply`). Fix it before the next. | The person has seen the hero part alone (the golem chest went chest → limbs) |
| 6 | **Realistic pass first** (section 3): real material read with crisp joints, chamfers, chips and forged metal. | It reads as stone / cloth / iron, not clay |
| 7 | **Stylise after** (clay pass, `CLAY=1`): softer chamfers, wider joints, broader noise, the same layout. | Realistic and clay versions shown side by side; the person picks |
| 8 | **Scale check in the real game before polishing** (section 6). | A play-camera frame beside the gates or props it must fit |
| 9 | **Rig, import, in-game frames** from the play camera and a free camera. | A frame of the real game, not only the studio render |

The person reviews at 5, 7 and 9. Never polish details (step 6) on a part whose proportions they haven't accepted.

## 2. Parts are separate meshes, never one blended field

- **One smooth-min field for a whole character melts everything together:**
  - hair into the beanie
  - the scarf into the chin
  - mitts into sleeves
  - boots into trousers

  The person called it "liquified" and had already asked for "each part alone, then fit together".
- **Mesh per group:** coarse-grid bounds → `mesh_from(group parts, bounds, step)` → colour by that group's parts → concatenate. Smooth blends (`k`) only *inside* a group (head + jaw + cheeks; the parts of one coat).
- Groups meet with crisp seams, like real layered clothes. The covered under-layer stays inside (hidden), or is trimmed.
- Save every group alone (`out/parts/<group>.ply`) for breakdown sheets.
- **Rigging separate shells:** bone heat (`ARMATURE_AUTO`) can miss a hidden island. After binding, copy weights to any unweighted vertex from the nearest weighted one (KD-tree). A rigid zone such as the keeper's head above z 1.34 keeps a head stiff.
- Organic skin is still one fused surface within its own group (`CHARACTER_SCULPT_TECHNIQUE.md`). This rule is about *different parts*: garments, accessories, stones, plates.

## 3. Realistic first, stylise after

- A clay or claymation game still starts from a believable real object: cut stone with flat faces, 45° chamfers, open joints over a recessed mortar core, chipped arrises and forged iron rings. Then a `CLAY=1` switch softens the same model:
  - chamfer 0.035 → 0.09
  - joint gap 0.02 → 0.03
  - grain → one broad undulation
- Starting "clay" from soft blobs reads as squished and has been rejected.
- **Vary repeated pieces.** Stacked courses, fingers and blocks get unequal heights and widths, small offsets, and different values on the left and right side. "All stones look the same size" has been rejected.
- **Faceted stone:** a rounded box with 7–11 random cut planes slicing 25–42% into the corners, broad shallow spalls and a few cracks. Fine pits read as pumice.
- **Metal bands** are a separate shell that sits 2–3 cm proud of the surface: a rounded-rect profile, full 360° (check the top view), flat iron, never on a head or arm unless the reference shows it.

## 4. Noise, detail and mesh resolution (the stripe trap)

| Rule | Check |
|------|-------|
| Sum-of-sine noise (`vnoise`: six plane waves) draws **parallel diagonal stripes** at fine scales. Use lattice value noise (`gnoise`, hash + trilinear fBm) for anything finer than about 10× the mesh step. | No hatching in a close-up render |
| Geometry detail smaller than about 3× the marching-cubes step aliases into stripes. Put fine grain in **colour**, not geometry. | Smallest geometry noise scale ≥ 3 × step |
| Knit ribs, grooves and seams: rib width ≥ 8× the step. Use fewer, broader ribs (beanie 18, cuff 22, scarf 16 at a 6 mm step). | No zigzag moiré on ribbing |
| Thin hanging capsules (locks, tassels, fringes, drips) read as **melted chocolate**. Use fat, short, swept shapes, or a modelled shell with a clean edge. | No feature thinner than about 4× the step hangs freely |
| Painted features (mouth, brows, laces, stitches) use **soft-edged masks**: weight = clamp(1 − (d − half) / 5 mm). Hard masks stair-step on the vertices. | No jagged painted edge in a face close-up |
| A shape's silhouette comes from its form, never from paint (a beanie dome, not a painted cylinder). A flat-topped "bucket" hat fails. | Side view reads as the real object |

## 5. Determinism and tooling traps

- **Field functions run per chunk of the grid.** Never draw random numbers inside one: every chunk would get a different layout. Draw all random sizes once when building the parts (`ptc_gate3.py` builds `pblocks` and the edges up front).
- Studio renders (`ptc_studio.py`):
  - use **absolute** output prefixes (a relative one lands in `C:\_work`)
  - the ortho frame follows the object's height, so give a wide `W,H` (1600,900) for wide props
  - make ¾ and top views by rotating a trimesh copy of the PLY
- Inside `(cd Tools && ...)` subshells, call `heavy_lock.py` by its absolute path (a relative `../_tools` broke a whole pipeline).
- **mf-bei:**
  - can return a stale unrelated image, or echo the input image back
  - open every result before using it, and retry with `new_chat` or `temporary_chat`
  - account slot 1, never slot 0
  - a result the person loves (even an accidental one) goes into `Concept/` under a clear name (`gate_mood_LOVED.jpg`)
- **Clips:**
  - a big layered "hang" offset on the arms caused TWIST-FAIL; remove it instead of clamping around it
  - normalise quaternions after any slerp
  - every exported clip passes `_tools/twist_check.py` (TWIST-OK)

## 6. Scale and clearance are numbers, checked early

- Keep one scale constant per character in code (`BodyScale` in `PTCColossus.h`). Scale the crack and attachment sites and the hit-test volumes with it.
- **Props the hero must pass** (gates, doors, arches) print and assert their clearance at build time, for example:

  ```
  GATE CLEARANCE: lintel 14.00 m, rope low 12.95, streamer tip 11.63; golem 9.9 m -> margin 1.77 m
  ```

  Hanging decorations (ropes, streamers, lanterns) count, not only the lintel.
- Before any polish, look at one play-camera frame of the hero next to the world pieces they must fit. "Golem too small" and "gate must be taller than golem" came after the details were done.

## 7. Reviewing your own render (before the person sees it)

Look at the full-size render and a face or detail crop. List, as a reviewer who hasn't seen the code:
1. parts melting into each other
2. stripes, hatching or moiré
3. drips or blobs
4. jagged paint
5. identical repeated pieces
6. wrong silhouette (bucket hats, cube shoulders)
7. pieces floating or sunk
8. clipping through rings or plates
9. scale against the world

Fix every point in one round (3 rounds per asset, then rebuild from the turnaround). Show the person the result with a one-line list of what changed.
