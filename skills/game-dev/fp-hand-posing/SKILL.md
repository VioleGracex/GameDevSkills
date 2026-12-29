---
name: fp-hand-posing
description: "Hands and grips (FP Hand Studio): pose first-person hands or any character holding an item, then check contact and clipping."
---

# First-person hand posing (`fp-hand-studio`)

Tool folder: `D:\UnrealProjects\_tools\fp_hand_studio`.
Also load `human-anatomy` before posing or judging hands.

## Hard rule (the person's, 7 Dec)
- Every first-person hand pose and grip is made here, through `dispatch_mcp_command` / the MCP tools, or keyed inside `_reference/JOINT_LIMITS.md` and then checked here. Never type finger angles into a script by eye (FangsInFourFour round 1: broken fingers).
- If the studio gives a bad result, fix the studio and do not route around it. That covers a correct pose REFUSED, a wrong pose passing, a squeeze overshooting, or a check that disagrees with the frame. Reproduce it in a small headless script, find the cause in `_tools/fp_hand_studio`, fix it, bump the version and CHANGELOG, and re-run.
- When the person asks to watch, work in a live Blender on their screen (bridge on), not headless.

## Scope (the person's, 24 Dec)
Not only first-person hands: every grip of every character (hero, NPC, enemy) is made and checked here on the real item, full-body rigs too. Each `fp_hand_audit_sheet.py --grip` sheet also writes `<sheet>.json`, the proof the v1 gate reads (`Docs/v1/grips.md`, item AN-13: first contact, middle and last contact). Never write that file by hand.

## Known causes, already fixed (2.0.9)
- The gate refused correct curls round round or tapered props: it tested finger capsules against the prop's bounding box. It now tests the real triangles.
- `squeeze_to_contact` overshot, bounced and left an unchecked pose: fixed steps jumped over the 0 to 1.5 mm window. It now bisects to contact and never leaves a too-deep pose.
- A `hold` passed with fingers left straight: it now fails with STRAIGHT FINGER unless the finger is named in `extended_ok`.
- Building clips: use the studio edit blend's own rig and mesh. The studio's arm rest differs from the source FBX, so poses keyed onto the FBX rig miss by 10 to 20 cm. In Blender 5, bake with `only_selected=False`, reset `matrix_basis` before each bake, and keep quaternion hemispheres continuous.

## Known causes (2.1.0)
- The thumb wouldn't close on the index: the thumb pad frame was a fixed guess. It is now measured per rig; rebuild old edit files.
- Snap Thumb was always REFUSED on thick hands (pads vs capsules). Fixed.
- **A hand mesh fails before posing if** its fingers are fused (faces between fingers past the first third of the first section) or its capsules are too thick to pinch. Check with `FangsInFourFour/Tools/blender/hand_weight_audit.py`: FingerParts colours, magenta = two-finger skin. Cutting the fused faces tears holes. Replace the mesh instead.

## Before posing
0. **Check the hand mesh first.** Close up from the first-person camera: 3+ edge loops at every knuckle, weights blended across PIP/DIP, pivots at joint centres. A crowd-grade hand (e.g. Rocketbox crowd) fails: replace it before posing. Tuning angles on it cost TideInHerMirror 600 min.
1. **Need:** the arms rig (UE bone names), the prop mesh, which hand holds it, and the grip (pinch, hold or other, with a reference or description). If the hand or grip is unclear, ask one question.
2. **Build the edit file** (once per game). Write `<Game>/Tools/fp_rig_config.json`. Required keys: `game_dir`, `out_blend`, `export_dir`, `arms_fbx`, `camera.eye`. Each entry in `props` needs `name`, `fbx`, `bone`, `frame_mode` (`box`: `bone_x`, `bone_z`; `shaft`: `bone_dir`, `bone_n`). The helper bones must exist in the arms FBX.
   ```powershell
   python D:\UnrealProjects\_tools\heavy_lock.py --game <Game> -- D:\steam\steamapps\common\Blender\blender.exe -b -P D:\UnrealProjects\_tools\fp_hand_studio\fp_rig_builder.py -- <config.json>
   ```
3. **Connect:** call `ping`, then `get_rig_state` (prop names, reach, wrist bend). Pass `blend_path` on every call: live calls are refused if another file is open, and headless runs need it. Use live Blender when it is open. Never close the user's Blender.
4. After an error that says a command "may or may not have run", read `get_rig_state` before sending it again.

## Pose order
1. Place the prop (`set_prop_transform`).
2. Place elbows, then hands (`set_hand_transform`). Keep wrists nearly straight (15° or less) and reach at 90% or less, so elbows stay bent. To turn a hand inward, move its elbow out and down. If a wrist stays cocked, pass `max_wrist_bend_deg: 14` to `set_hand_transform` (2.3.0) instead of writing your own aim search, then re-check the grip. A refusal ending in `HINT: forearm_<side> is already rolled ...` means the forearm is twisted near its limit: roll it back before posing fingers.
3. Start from the nearest preset (`list_hand_presets`, then `apply_hand_preset`). Change single digits (`set_finger_angles`) only to close gaps the squeeze cannot. Never tune all fingers by eye from zero.
4. Close the grip: `squeeze_to_contact` (four fingers, needs `target_prop_name`) and `snap_thumb_pinch` or thumb angles. Or paint finger zones (`paint_grip_zone`) and run `solve_painted_grip` (needs `grip_type`). There is no palm zone.

## What a good grip looks like
- The item could not fall: something carries its weight from below, or two sides squeeze it. Larger or heavier items need more contacts and the palm.
- Soft pads press, not nails or finger sides. Turn the wrist or thumb roll until the pad faces the surface.
- The grip fits the object: wrap a handle, pinch a thin item, cradle a large one. Follow the reference over any habit.
- All five fingers have natural bends. Idle fingers curl loosely and touch nothing by accident.
- The camera can read what the item is and the part that matters.

## Check every held pose
When the clip is done, `anatomy-check` runs the grip check together with every other anatomy check (`--only grip` for the grip alone). It looks at the first, middle and last frame of each clip; the steps below still cover the frames in between.
Run all four, on each hand that holds something, on every key pose and several in-between frames.

1. **Contact check:** `check_grip_contact` with `side`, `grip_type` (`pinch` = thumb and finger squeeze; `hold` = two or more contacts carry or squeeze it) and `target_prop_name`; add `extra_held` for extra parts of the same item. It measures skin contact and clipping only (limits in `grip_limits.py`). It knows nothing about mass or balance, so `passed` does not prove the item would stay put. Never call a pose passed while it fails, or with `check_environment=false`.
2. **Six-side sheet**, then look at every panel and the first-person view:
   ```powershell
   python D:\UnrealProjects\_tools\heavy_lock.py --game <Game> -- python D:\UnrealProjects\_tools\fp_hand_studio\fp_hand_audit_sheet.py --blend <edit.blend> --frame <N> --side <l|r> --prop <Mesh> --grip <pinch|hold> --xray --out <sheet.png>
   ```
   `PASS`/`FAIL` is the contact check. `NO CLIP` (no `--grip`) says nothing about the grip. Drop `--xray` for a solid colour sheet. A headless sheet reads the saved file, so save first.

3. **Prop vs own arm.** `check_grip_contact` tests every held prop against both forearms and upper arms (`held_vs_limbs`); `PROP THROUGH ARM` is a fail. Sleeves and the torso are not covered: check those on the side and top panels by eye.
4a. **ROM v2 (games after the person approved it, `FPHS_ROM=v2`, studio 2.3.4+):** wrist judged per axis (flex 85 / ext 75 / radial 25 / ulnar 35), elbow 155 with hyperextension 10, forearm roll 95; a wrist flexed past 40 refuses a finger curled over 120 (MCP + PIP, tenodesis: a fist needs the wrist near straight or extended); with the elbow straight and fingers closed, wrist extension over 60 is refused (2.3.5). Numbers: `_shared/JointROM/joint_rom.json`. Without the variable the older limits below apply.
4. **Wrist and elbow.** The safety gate refuses scripted changes that break wrist bend 70 / roll 35, elbow 145 / twist 20, or forearm roll 60. That is only the joint limit: for a grip, `get_rig_state` `wrist_bend_deg` above 15° is still a fail.

Look for: air gaps, anything passing through the item, the other hand or scene, kinked wrists, locked elbows, odd finger bends. If a panel does not show the contact, say so instead of passing it.

For a quick look: `render_hand_preview` with `angle` = `fp`, `palm`, `side` or `three_quarter`.

## Motion rules and timing (2.2.4)
- Read `_tools/fp_hand_studio/Docs/motion_reference/FP_MOTION_RULES.md` before keying any FP action. It covers grip anatomy (metacarpal cup, finger cascade, thumb opposition, trigger finger kept straight outside aim/fire), arm angles, the IK_Gun two-hand socket pattern, the weight beats and phase timelines per weapon and action. Section 0 lists where our joint limits override the research numbers.
- New presets: Musket Stock-Wrist Grip, Trigger Finger Indexed, Forestock Cradle (Musket), C-Clamp, Ramrod Pinch-Draw, Paper Cartridge Pinch, Thumb Cock Pull, Bolt Handle Grasp, Pump Slide Grip, Grenade Spoon Grip, Saber Grip, Pull-Ring Hook. Each has an `arm` note (forearm roll and wrist deviation) for the IK pose.
- Put keys at the phase times in `_tools/fp_hand_studio/motion_templates.json`, scaled to your clip length. After baking, run `python motion_guard.py --blend <file> --start A --end B --beats <template>`. It checks the counter-move before the action, a fast snap into contact that stops, a 3-15% overshoot then settle, and the recoil kick vs recovery. It passes only when SPEED and BEATS both pass.
- Learning from clips we may not ship (`_reference/fp_motion_study/`): watch the strips and use `timing.json`, then key our own motion. Never import, retarget or copy their keys or files. Shippable FP clips: `clip_search.py "<action> first person"` (Pogle FP Melee CC0).

## Animated clips
- Key poses with `save_keyframe`. After keying, run `motion_guard.unwrap_action_eulers(action)` in Blender to stop 360° spins, and read quaternions sign-safe (`w >= 0`).
- Run `check_grip_contact` on every 3rd frame across the whole held range, not only on key poses (contact is one frame at a time).
- No roll jump over 45° between frames on the wrist or forearm (`motion_guard` reports it as `roll_jump_deg`).
- Strip scale keys before export: any bone scale ≠ 1 is a fail (TideInHerMirror had ×7 scale baked into fetch clips).
- Speed check on every frame (needs the saved file; mark deliberate fast beats with `--fast`):
  ```powershell
  python D:\UnrealProjects\_tools\heavy_lock.py --game <Game> -- python D:\UnrealProjects\_tools\fp_hand_studio\motion_guard.py --blend <edit.blend> --start <F0> --end <F1> --fps 30 --fast <A-B>
  ```
- Show actions as clear beats: reach, grip, act, release. The item moves only while gripped.
- Export with `bake_export_ue5` once the checks pass.

## Report
Say which frames and hands were checked, the results, the sheet paths, and anything not checked.

A worked two-prop case (box in one hand, thin stick in the other): `D:\UnrealProjects\_tools\fp_hand_studio\Docs\examples\matchbox_grip.md`.

## Full description (for search)
Pose and animate first-person hands holding props in Blender 5.3 with the fp-hand-studio MCP server, then check contact and clipping. Use when posing FP hands, recreating a reference grip, holding any prop, or animating one- or two-handed actions for a UE5 first-person game.
