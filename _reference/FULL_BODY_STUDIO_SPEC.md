# Full Body Studio: design spec (not built)
The full-body sibling of FP Hand Studio. It takes any humanoid model and locks its rig. It gives every bone human range-of-motion limits and body capsules, retargets library clips onto it with those limits enforced every frame, and exports a UE-ready FBX plus a report. That way a clip can't break, deform or pass through the body.

## Form
- **Blender 5.3 addon + stdio MCP server**, copying FP Hand Studio's working pattern: addon TCP bridge (new port **9878**, env `FBS_TCP_PORT`), main-thread dispatcher, headless fallback.
- Folder: `D:\UnrealProjects\_tools\full_body_studio\` (`blender_addon/full_body_studio/`, `mcp_server.py`, `body_kinematics.py`, `body_limits.py`, `body_collision.py`, `clip_audit.py`, `Docs/`).
- Registered in `D:\UnrealProjects\.mcp.json` as `full-body-studio`. Heavy runs (headless bakes, sheets) go through `heavy_lock.py`.
- Hands are delegated to FP Hand Studio: Full Body Studio sets wrist targets and calls FP Hand Studio for finger poses and `check_grip_contact`.

## Reused from FP Hand Studio (copy, then generalise)
| Part | From |
|---|---|
| MCP plumbing | `mcp_server.py` `TOOLS`/`_schema`, `_call_live_blender`, `_call_headless_blender`, `execute_tool` |
| Safety gate | `__init__.py` `dispatch_mcp_command`, `_snapshot_pose`/`_restore_pose`/`_pose_safety_faults` |
| Geometry | `hand_kinematics.py` `seg_seg_closest`, `point_obb_signed_dist`, `swing_twist_y`, `untwist_y`, `get/set_bone_quat`, `SCHEMES`+`detect_scheme` |
| ROM audit | `measure_rom_violations` pattern, extended to all bones |
| Mesh contact | `tactile_physics.py` `_query_bvh_signed`, `_build_opposite_hand_bvh` generalised to any body part |
| Motion | `motion_guard.py` `iter_action_fcurves`, `unwrap_action_eulers`, `audit_motion_speed` (+ roll-jump, jerk) |
| Arms | `fp_rig_builder.py` 2-bone IK + `LIMIT_DISTANCE` 90% reach clamp, pole calibration, twist split, YXZ limiter |
| Views | `fp_camera_rig.set_studio_view`, `fp_hand_audit_sheet._stitch_sheet` six-view sheet |
| One limits table | `grip_limits.py` pattern, as `body_limits.py` (seeded from `_reference/JOINT_LIMITS.md`) |

## Pipeline and MCP tools
| # | Tool | Input | Output | Gate (refuses on fail) |
|---|---|---|---|---|
| 1 | `import_model` | FBX/GLB path, unit hint | armature + mesh in scene, bone count, tri count | Nanite off, unit scale |
| 2 | `map_skeleton` | optional manual map JSON | map to UE names; scheme detected (UE, Rigify, Quaternius, MakeHuman, Mixamo-named, Rocketbox) | every required bone mapped |
| 3 | `lock_base` | target rest (`A`/`T`) | rest pose aligned, facing +X, scale 1, quaternion sign fixed; writes `rig_lock.json` | no scale ≠ 1, facing within 2° |
| 4 | `grade_mesh` | — | per joint: edge loops, weight-gradient score, pivot offset; PASS/REPLACE | REPLACE stops the pipeline (no tuning on bad meshes) |
| 5 | `apply_rom_limits` | optional per-character overrides | Blender limit-rotation constraints + swing/twist cones per bone | — |
| 6 | `build_body_capsules` | margin mm | capsules per segment fitted to the skinned mesh (head, chest, belly, pelvis, upper/lower arm, hand, thigh, calf, foot), saved to `capsules.json` | capsules cover ≥ 95% of the mesh verts per segment |
| 7 | `audit_weights` | test poses (auto: elbow 120°, knee 130°, shoulder 90° raise, wrist roll 60°) | volume loss % per joint, candy-wrapper flag, renders; option `add_twist_bones` | volume loss ≤ 15% at every joint |
| 8 | `balance_overlay` | frame | CoM (segment-mass table) vs support polygon, distance cm, overlay draw | standing pose: CoM inside support |
| 9 | `retarget_clip` | clip path + `licence.json` entry | clip on locked rig; every frame clamped to cones, capsule overlap pushed out by smallest swing (≤ 30° total, `JOINT_LIMITS.md` rule 3); per-bone clamp counts | licence must be CC0/CC-BY/MIT and recorded; Mixamo-named source files are refused unless the manifest shows a non-Mixamo origin |
| 10 | `check_clip` | frame range, held props | the playbook check table: rom, roll-pop, limb-jump, self-hit, prop-body (prop vs **every** capsule incl. the holding arm), foot-slide, balance, scale-key, additive flag | any warning = FAIL |
| 11 | `pose_hands` | side, prop, grip | calls FP Hand Studio presets + `squeeze_to_contact` + `check_grip_contact` | grip PASS |
| 12 | `render_audit_sheet` | frame(s), views | six-view + play-camera sheet, 12-frame strip, capsule/CoM overlays, JPG 720p | — |
| 13 | `export_ue5` | out dir | FBX (UE axes, no scale keys, additive flag in name) + `report.json` | only after `check_clip` PASS |
| 14 | `get_body_state` | — | map, lock, limits, capsule count, last check summary | — |

Every pose-changing tool runs through the snapshot/restore gate. A change that adds a ROM breach, a self-hit or a balance fault is rolled back, and the tool says which bone to move.

## Panel (N-sidebar, Full Body Studio)
- **Base:** Import, Map skeleton (scheme badge), Lock base (status chip), Grade mesh (green/red per joint).
- **Limits:** a table per bone (swing/twist sliders, override toggle) and a 3D cone overlay.
- **Collision:** a capsules show/hide toggle, a margin slider, and live self-hit count in red.
- **Balance:** a CoM marker, the support polygon and the distance readout.
- **Clip:** load, licence chip, retarget, scrub bar with red ticks on failing frames, check, export.

## Acceptance tests (what proves it works)
1. **Quaternius UAL human + Quaternius walk/run/attack:** after `retarget_clip` + `check_clip`, 0 rom, 0 self-hit, foot slide < 2 cm, balance clean on idle.
2. **UE mannequin + RetentionPolicy `A_Hammer_A2`** (a known bad elbow): `check_clip` reports the elbow breach and the frame. After the clamp it passes, and the sheet shows the elbow bent.
3. **CombatMegaPack Warhammer set** (17 warnings in its log): the prop-body and roll-pop faults are reproduced, then cleared by retarget + push-out.
4. **Rocketbox crowd hand:** `grade_mesh` returns REPLACE (the TideInHerMirror T-13 lesson).
5. **Scale-key clip:** `lock_base`/`check_clip` flag a ×7 scale key.
6. **anatomy-reviewer** on the six-view sheets of tests 1–3: no faults.

## Build estimate (30-min steps)
| Step | What | Steps |
|---|---|---|
| 1 | Copy MCP + bridge + gate skeleton, new port, ping/get_body_state | 2 |
| 2 | `import_model`, `map_skeleton` (scheme table), `lock_base` | 3 |
| 3 | `body_limits.py` + `apply_rom_limits` + all-bone `measure_rom_violations` | 3 |
| 4 | `build_body_capsules` + self-hit + prop-body | 4 |
| 5 | `grade_mesh` + `audit_weights` (+ twist bones) | 4 |
| 6 | `balance_overlay` | 2 |
| 7 | `retarget_clip` with per-frame clamp + push-out, licence gate | 5 |
| 8 | `check_clip` (all checks over a range) + motion audit | 3 |
| 9 | `pose_hands` bridge to FP Hand Studio | 2 |
| 10 | Panel UI | 3 |
| 11 | `render_audit_sheet`, `export_ue5` + report | 2 |
| 12 | Acceptance tests 1–6, skill `full-body-posing`, docs | 4 |
| | **Total** | **37 steps ≈ 18.5 h** [estimate] |

A first useful cut, steps 1–4 + 7–8 (20 steps ≈ 10 h), already blocks rig, ROM and self-intersection faults on library clips.
