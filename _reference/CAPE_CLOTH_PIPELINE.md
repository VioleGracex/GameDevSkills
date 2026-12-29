# Cape and cloak pipeline: a simulated cloth that plays as plain bones

Built for **AuditorBelow** (Maren's hooded slate cloak, 10–14 Dec 2026). The person approved the result on 14 Dec ("done fixed gj").
The kit with every script, the mesh, textures and diagnosis tools is `_share/cape_cloth_kit.zip`.
**On this PC:** AuditorBelow isn't here. Every script, the mesh, the clips, the textures and the shake tools are in `_library/CapeClothKit/` (`blender/`, `model/`, `textures/`, `unreal/`, `shake_tools/`). Copy the scripts into `<Game>/Tools/blender/` and adapt their names and paths. Blender is at `D:/steam/steamapps/common/Blender/blender.exe` and Unreal at `D:/Unreal/UE_5.8`. Run everything through heavy_lock.

Read this before making any cape, cloak, robe, long coat tail or hood on a rigged character.
Load `game-clothes`, `human-anatomy` and `depth-fighting` with it.

## The idea in one paragraph
- Cloth is simulated offline in Blender, as wool on the character's real body, through every clip the game plays. It is then **baked to bones**.
- The game plays ordinary skinned bones: no Chaos cloth, no runtime simulation, no Animation Blueprint. It costs nothing at runtime, looks the same on every machine, and never explodes or tunnels.
- The price: offline time, and cache discipline (below).

## Pipeline (scripts in `AuditorBelow/Tools/blender/`)
| Step | Script | What it does |
|---|---|---|
| 0. clip poses | `hero_build.py --poses` | Dumps every clip's bone matrices to `clip_poses.npz`. The cloak is fitted against these, so rerun it when any clip changes. |
| 1. shape | `cloak_build.py` §1 | One continuous grid sheet: hood crown → face rim → cowl → shoulders → over the upper arms → long back. Each height ring is the convex hull of the torso plus the hanging arms, so the cloth spans hollows and never dips into them. It only falls straight or outward; gravity folds are added outward. |
| 2. target weights `W` | `cloak_build.py` §2 | Each vertex gets the weights of the nearest body triangle (forearm weight is folded into the upper arm, so the drape stops above the elbow). Cloth lying on an arm takes the sleeve's weights. The long back rides a 3-bone chain (`Cloak_Upper/Mid/Hem`, parented to Spine2). Rows above the neck blend to 100% head. 16 + 6 smoothing passes, 5 influences. |
| 3. cape chain | `cloak_build.py` §3 `solve_chain` | Per frame of every clip, the 3 chain bones hang by gravity and drag, then lift until the back clears the trunk, legs and floor. Spikes are median-filtered; loops are made seamless. |
| 4. cloth sim | `cloak_sim.py` (top half) | Position-based wool on the grid, through every clip, against her real skinned body. It is pulled softly towards the skinned target `W` (`FOLLOW`: 1.2% on the long back, up to 100% at the hood). Collision runs along rays from the spine/neck/head axis (the jacket's stand collar is an open shell, so "nearest face" leads inside it). There is a stiff yoke round the neck, and wind and updraft per clip. About 100–270 s per clip, 35 min for 16 clips. |
| 5. bake | `cloak_sim.py` (below `# ==== bake`) | Skinning decomposition: 128 helper bones `Cloak_h00..h127` (farthest-point anchors, denser on arms and shoulders). Each vertex gets 7 nearest helpers plus the head. There are 7 rounds of weight refinement, then a per-frame transform fit for every clip. The result is about 4 mm RMS error. Each helper is parented to its upper arm, a cape-chain bone or Spine2, so cross-fades blend well. 30–60+ min. |
| 6. weights out | `cloak_sim.py` (weight table) | Final table `WIX/WVAL`, 8 influences. **The neck zone rides the body (see Lesson 1).** |
| 7. export | `hero_build.py` | `SK_Maren.fbx` (mesh + all helper bones); `--clips` keys the chain + helpers into every `A_*.fbx`. |
| 8. Unreal | `Tools/ue_content.py` `AB_IMPORT=hero` | Re-imports the mesh and clips, re-applies the materials (re-import resets them to grey), and gives every clip lossless compression (Lesson 2). |

**Run** (from the games root, always through the gate):
```
python _tools/heavy_lock.py --game AuditorBelow -- "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P AuditorBelow/Tools/blender/hero_build.py -- [--clips] [--poses]
AB_IMPORT=hero python _tools/heavy_lock.py --game AuditorBelow -- "E:/Unreal/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" <proj>/AuditorBelow.uproject -run=pythonscript -script=<proj>/Tools/ue_content.py -unattended -nosplash -nullrhi -nop4
```

## Caches: read this before touching `cloak_sim.py`
- Sim cache `_work/cloak_sim_<key>.npz`. Its key is the input arrays plus `cloak_sim.py` text **above** `# ==== bake`.
- Bake cache `_work/cloak_bake_<key>.npz`. Its key is the **whole** `cloak_sim.py` plus the sim key. It stores the refined helper weights `WC`, the per-clip bone transforms, and the reconstruction.
- **The mesh's helper weights and the clips' helper keys must come from the same bake.** For a mesh-only change (weights, the neck zone), reuse the bake the clips in Unreal were keyed with:
  `AB_BAKE_FORCE=<abs path>/_work/cloak_bake_<key>.npz`. The bake a mesh was built from is named in its build log ("cloth bake from cache …").
  Re-baking without re-exporting every clip gives the mesh weights the clips don't match.
- A changed clip or body needs `--poses`, then a full rebuild (sim + bake + `--clips`), then a full re-import.

## Lessons (each is a check that can fail)
1. **Per-frame-fitted helper bones jitter where the sim fights a collider.** Round the collar, the sim pushed the cloth out of the neck every frame. The refitted helpers wobbled a few tenths of a pixel each frame and read as "the cape shakes at the neck" on the title screen. The skeleton itself was smooth.
   - **Fix:** cloth that sits on the body (shoulder tops, clasp, collar, hood: from 8 cm under the neck base up) takes the body's own smooth weights. It fades back to the sim over the next 8 cm (`NECK_K` in `cloak_sim.py`). Only cloth that really hangs free stays on the helpers.
   - **Check:** space-time slice through the zone on an idle capture (tools below). The streaks must be smooth curves, never a comb.
2. **Unreal's default ACL compression pops skinned cloth.** Its 16-frame segments made the whole body jump 2–4 mm every 0.533 s in idle. Hero clips (the 128 helper keys included) use `/Engine/Animation/DefaultRecorderBoneCompression` with `allow_frame_stripping=False`, set in `ue_content.py` on import.
3. **Fine weave textures boil under sub-pixel motion** (moiré on an idle character). Keep the herringbone big enough to read at play distance: tiling 0.55 per UV unit (1 UV = 10 cm), normal strength 0.75. Judge from the title/play camera, not close-ups.
4. **Morph springs were dead code.** `ABHero::TickCape` drives `CloakSwing`/`CloakSway`, but the log says "AB hero morphs 2, cape off, sway off": the imported morph names don't match. Either fix the names (log `GetMorphTargets()` names) or delete the springs. The baked cloth already moves the cape. (Open as of 14 Dec.)
5. **Two earlier capes were rejected (10 Dec):**
   - A hood plus bell capelet made from the body's surface: "looks like a hijab", arms through it.
   - A downloaded "Spartan Cape" (CC-BY) fitted to her: the person said "remove cape ... for now it is so bad".

   A cloak modelled from the body's convex hull and simulated against her own clips was accepted.
6. **Diagnose before fixing.** Three "fixes" (springs, weave, compression) each solved a real but different problem, while the person kept seeing the shake. What found it:
   - switch-off captures, one suspect per run: pose frozen, morphs off, FXAA, shadows off, plain cloth;
   - the idle start fixed in test runs, so runs compare like for like;
   - the frame-to-frame jitter score per region;
   - space-time slices of the person's own video next to ours.

## Diagnosis tools (in the kit, `shake_tools/`)
- `score2.py <dirs>`: per-region jitter `|F(t) − (F(t−1)+F(t+1))/2|`. Smooth motion scores about 0; shake and shimmer score high. The neck zone went from 3.5 to 0.9–1.45 with the fix.
- `track.py <dir>`: sub-pixel phase-correlation tracking of patches. Uneven steps on one part while the face moves smoothly mean geometry stutter.
- `slit.py <dir> <row> <x0> <x1>`: space-time slice (one image row per frame, stacked). The fastest way to see shake.
- `bones.py <log>`: per-bone step, jerk and reversal counts from an `AB tb` per-frame bone log.
- Game switches used: `-abtitlefilm` (title frames 6–14 s plus a per-frame pose log, fixed idle start), `-abfreeze`, `-abnomorph`, `-abcloakn=` / `-abcloaktt=`, `-abcmd="<console command>"`.

## Materials (`ue_content.py` `cloth_material`, maps by `Tools/make_cloak_wool.py`, CC0)
- Herringbone wool: normal map plus a mask (R occlusion, G roughness offset, B yarn variation), and a 1 m weathering macro map.
- Two-tone warp and weft yarn, crease occlusion from vertex colour R and wear from G, fresnel fuzz, roughness 0.86, low specular.
- Lining is a second slot (`M_Lining`).

## Licences
- Body: Microsoft Rocketbox Female_Adult_04 (MIT).
- Cloak mesh, sim, bake, scripts and wool maps: made by us (CC0).
- `clothes_lib.py`: from the `game-clothes` skill (ours).
