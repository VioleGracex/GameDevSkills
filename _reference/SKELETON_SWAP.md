# Skeleton swap: put the character on the clip pack's skeleton (for Claude, Gemini and every other agent)

**Status: IN TEST (12 Dec 2026).** Proven in Blender on one human (a copy of the PriceOnYourHead porter). Not yet imported into Unreal. Read "Not proven yet" before using it on a real game. New findings go at the bottom.

## The rule
For a **new** human character, swap the skeleton **once**; don't retarget every clip.
- **Old way (keeps failing):** keep the character's own rig (Rocketbox `Bip01`, etc.) and bend every clip to fit it. Every clip brings new arm, wrist and lean errors, and each gets patched by hand.
- **New way:** rebuild the character on the clip pack's skeleton, keeping the artist's mesh and skin weights. Clips from that pack then play with no correction.

Standard skeleton: **Mesh2Motion human** (UE4-style names: `root, pelvis, spine_01-03, neck_01, head, clavicle_l, upperarm_l ...`, T-pose).
Do **not** swap a game whose rig is already locked or whose clips already work. The swap happens before any clip is wired.

## Which case is it?
| Clip source and character | Do this |
|---|---|
| Same names, parents and rest rotations | Share the skeleton. No retarget. |
| Character has its own rig (Rocketbox, Rigify ...) | **Swap the skeleton** (below). |
| Quaternius UAL1/UAL2 clips on the Mesh2Motion skeleton | Same names, different rest pose (median 5 deg, neck up to 28). One automatic rest conversion, the same for every clip. Never per-bone fixes. |
| UE Manny clips | A real retarget (IK Retargeter). Manny has 5 spine bones, so its `spine_03` is a different part of the back. Never match by name only. |
| KayKit (23 bones), animals, creatures | Not covered here. |
| Mixamo data, UEFN mannequin (comes from Fab) | Not allowed. |

## How to swap
Scripts: `_work_skeleton_swap/swap_skeleton.py` (swap), `play_check.py` (play clips and render), `map_rocketbox_to_m2m.json` (bone map).
1. Work on a **copy**. Write the bone map: standard bone -> old bone.
2. Pose the old rig's arms, hands, fingers and legs to the standard skeleton's rest directions. **Leave trunk, head and feet in the body's own posture.**
3. Bake that pose into the mesh **and every shape key** (Blender can't apply an armature modifier on a mesh with shape keys: do the skinning by hand).
4. Build a new armature: the standard's names, order and exact bone **rotations**, with joints at **this body's** positions.
5. Rename the vertex groups 1:1 so the artist's weights stay. Keep extra bones (face) as children of the mapped bone.
6. Play a clip: copy local rotations, scale the pelvis movement by the hip-height ratio. Nothing else.
7. A bad pose in every clip = fix the rest pose or the weights **once** in the swap. Never patch single clips for it.

Commands (one heavy job at a time, from `_work_skeleton_swap/`):
```
python ../_tools/heavy_lock.py --game <Game> -- "D:/steam/steamapps/common/Blender/blender.exe" -b src/Porter.blend -P swap_skeleton.py -- --master src/m2m/skeleton.glb --map map_rocketbox_to_m2m.json --out out/porter_swapped.blend
python ../_tools/heavy_lock.py --game <Game> -- "D:/steam/steamapps/common/Blender/blender.exe" -b out/porter_swapped.blend -P play_check.py -- out/play src/m2m/walk.glb src/ual/UAL1_Standard.glb::act=Walk_Loop
```

## Checks
- 0 badly weighted vertices; shape key count unchanged.
- Limb direction error against the source clip near 0 deg; trunk lean change the same as the source.
- Look at full-size frames: rest, arms overhead, elbows bent, walk, sprint, fists; front, side, 3/4 and both hands.
- `_tools/twist_check.py` still applies to every clip. `_reference/JOINT_LIMITS.md` and `ANATOMY_MISTAKES.md` still apply.

## Unreal 5.8 settings (from Epic's docs and engine headers; not run by us yet)
- Translation retargeting on the skeleton: root, IK and weapon bones = Animation; pelvis = AnimationScaled; all others = Skeleton. This corrects bone lengths only, never rotations, so the rest rotations must already match.
- `USkeleton::SetBoneTranslationRetargetingMode` is C++ only. `DuplicateAndRetarget` is deprecated in 5.8: use `RunBatchRetarget`.

## Test results (porter, 12 Dec)
- Swap: 0 badly weighted vertices, all 176 shape keys and 12 face bones kept.
- 9 Mesh2Motion clips: 0.0 deg limb error, trunk lean within 1 deg. The walk, sprint, kneel, fist-pump and wall-run frames were looked at; the other clips have numbers only.
- 3 Quaternius clips (walk, sword, punch): within 4.4 deg after the one conversion. Frames not looked at yet.

## Known problems
- **Forearm twist** over our 20 deg limit comes with the clip: walk 25, pickup 41, sprint 46, punch 55, sword 117. Likely fix: forearm twist bones (untested).
- **Bulky gear:** the sprint's right fist goes into the holster. A swap does not fix clashes with an outfit; check each body.
- **Stretching:** a few edges on the body and straps stretch too much. Cause not found.

## Not proven yet
1. Overhead, deep elbow, sword and punch poses by eye.
2. Twist bones and the stretched edges.
3. Unreal import, shared skeleton, and the settings above (`_work_skeleton_swap/ue/`, FBX ready).
4. A second body (different build, female, stylised), held weapons, and first-person arms.

Resume notes: `_work_skeleton_swap/RESUME.md`.

## Findings log
Add one line per result: date, who, what was tested, what happened.
- 12 Dec 2026, Claude: the porter swap above works in Blender; paused before the Unreal import.
- 13 Dec 2026, Claude: PriceOnYourHead porter imported into UE 5.8 on the M2M skeleton (FBX, 8 clips, 175 morphs kept). Clips play uncorrected; the odd shoulder from mixed Rocketbox/M2M retargets is gone in game stills. Needed: root/pelvis translation modes set in C++, a bone-name alias map in code that still looked for Bip01 names, play rates from measured clip speeds (walk 76, jog 458, crouch-walk 57 cm/s), and the grab timed from the clip's own hand path (hand out at 0.33 s).
- 12 Dec 2026, Claude, studied (transcripts and a few frames, nothing run by us): Clydiie's Claude samurai game https://www.youtube.com/watch?v=rAht11qJka0 (swap part 1:57 to 3:20) and the Combat Fury setup guide https://www.youtube.com/watch?v=crJM8oRoBxw (swap part 2:30 to 13:00).
  - **Agrees with our rule:** one shared skeleton for body and clips. A hidden body that the visible one copies every frame is the poor way (costs fps). After the swap, new characters already rigged to that skeleton dropped in easily.
  - **Different job from ours:** the character there was already rigged to Manny, so the old clips were converted to Manny once and saved. Our swap puts a differently rigged body on the clip skeleton in Blender. The video does not cover that step.
  - **Unreal checklist to try:** in the IK Retargeter, root chain translation = Globally Scaled; leg IK goals Blend to Source = 0; pin `ik_foot_l/r` to `foot_l/r`, `ik_hand_gun` and `ik_hand_r` to `hand_r`, `ik_hand_l` to `hand_l`. Batch-export the clips to a new folder, then repoint everything that uses the old skeleton (montages, blend spaces, anim code), copy the sockets, and add any extra weapon bone to every new skeleton with the same exact name.
  - **Replace Skeleton is not a conversion:** it only looks right when the rest poses already match. The author says some packs labelled UE5 still play badly, so test one clip first.
  - **Their first try failed while Claude reported that it worked** (arms stretched, body twisted). Work on a copy, and look at full-size frames of arms, hands, feet and grip before saying it works.
  - **Do not use their assets:** Combat Fury, Fab/Marketplace packs and the UEFN mannequin are banned for us.
- 12 Dec 2026, Claude: TwinDepthLance hex-knight (armoured man, CC-BY rig) swapped onto the Mesh2Motion skeleton and imported into Unreal 5.8: 10 clips play uncorrected in real game frames (idle, run, thrust, parry, jumps, land, hit, death, victory). Needed on top: rigid armour pieces kept on one bone each, elbow pivot moved 3 cm in, wrist limits solved per frame for the two-handed spear, cape simulated and baked into its own bones. The imported skeleton carries a 100x root: anything attached to a bone needs absolute scale.
- **13 Dec, body type and proportions:** the swapped porter copy (`_work_skeleton_swap/out/porter_swapped.blend`) keeps the porter's own build (shoulder-to-hip joint span 2.38) while Mesh2Motion's skeleton is 1.95, so the joint check sees every M2M clip as dislocated at the spine, neck and fingers. A swap must also take the master skeleton's proportions (or the clips must be re-proportioned) before clips are judged. On that male body, M2M `walk` keeps the elbows under 30% into the torso, but `walk-female` sends them 37% in with crossing knees, and `run-female` 74%. The body-fit check in `anatomy_gate.py clips` now reports all three.
- 14 Dec 2026, Claude: RollForRealms (side project), 11 Meshy AI races swapped onto the UAL1 armature (Mesh2Motion bone names, Quaternius rest; `Head` capitalised) so the game's UAL clips play uncorrected. Scripts: `_side/RollForRealms/_work/sks/` (`swap_meshy.py` = swap_skeleton.py + Meshy FBX import + finger-less hand aligned head->tail to the master's hand->middle_01; `clips_export.py` keeps 15 clips, pelvis/root moves x hip ratio, exports one FBX per race with its own skeleton). All 11: 0 badly weighted verts, hip ratio 0.72 (goblin) to 1.12. Meshy rigs are 22 bones, no fingers, spine named in reverse (Hips>Spine02>Spine01>Spine). **A swap keeps the source's weights, faults included:** the Meshy demon had cape and wings on `neck` down to the ankles and the cape back on the thighs, so the jog dragged the cape across the floor; fixed once on the swapped copy (`fix_demon.py`: neck weight below the shoulders -> spine/pelvis by height, leg weight behind the legs 70% to pelvis). The old setup it replaced (all races on one Orc skeleton + per-race IK retargets) was the "broken skeleton". UE 5.8 Interchange warns "invalid bind poses, rebind at time zero" on these FBX; harmless here because frame 0 is the rest pose.
- 14 Dec 2026, Claude (RollForRealms, follow-up): Mesh2Motion `walk-female` moved onto the 5 female races with a world-space rest delta (pelvis move x hip ratio, time scaled so the planted foot matches the UAL walk speed). The time scale must give a whole number of frames, or UE 5.8 Interchange rejects every clip in the FBX ("length not compatible with import frame-rate"). Long coats and skirts weighted to the thighs stretch between the legs: moving leg weight on vertices far from the leg bones to pelvis (`anim_fix.py --cloth`) makes them hang from the hips. **Import trap:** re-importing onto an existing `SK_<Race>_M2M_Skeleton` silently drops all the clips, and two imports in one project at the same time (another session's UnrealEditor-Cmd) break each other's payload temp files. Delete the race folder's `.uasset` files on disk while no Unreal process has the project open, then import alone.
