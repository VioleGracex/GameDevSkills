# ROM + Anatomy Check

## Overview
A portable copy of the D:\UnrealProjects anatomy gate. The Blender scripts measure from joint positions, never from
bone axes, so they work on any skeleton naming (UE Manny/Quinn, Mixamo-style names, Rigify, Mesh2Motion, custom).
Limits come from `scripts/_shared/JointROM/joint_rom.json` (each limit sourced) and `references/JOINT_LIMITS.md`.

## Dependencies
- **Blender** 4.x/5.x (found by `BLENDER_EXE`, PATH or the usual install folders).
- In `D:/UnrealProjects` use the anatomy gate (`_tools/anatomy_gate.py`) instead: same checks, and it stamps the pass. This portable copy is for every other project.
- `references/` holds copies for other PCs. On this PC the masters are `_reference/JOINT_LIMITS.md` and `_reference/ANATOMY_MISTAKES.md`; `sync` refreshes the copies.

## Quick Start
```
uv run D:/UnrealProjects/.claude/skills/human-anatomy/rom-check/scripts/rom_check.py model  Hero.fbx --out _work/anat/model --body human
uv run D:/UnrealProjects/.claude/skills/human-anatomy/rom-check/scripts/rom_check.py clips  Hero.fbx Walk.fbx Run.fbx --out _work/anat/clips --body human
uv run D:/UnrealProjects/.claude/skills/human-anatomy/rom-check/scripts/rom_check.py twist  Clips.fbx --rest Hero.fbx --out _work/anat/twist
```
Read only `<out>/summary.json` (ok, fail_count, fails, sheets). Never paste the log.

## Utility Scripts (`scripts/rom_check.py`)
| Command | What it does | Exit |
|---|---|---|
| `model <rig> --out D --body human\|arms [--joints spec.json]` | Poses every joint at rest/half/full range, checks pivots, gaps, pass-through; renders sheets front/side/back/top. `--joints` for machines/creatures: `[{"name","bone","axis","min","max"}]`. | 0 pass, 1 fail, 2 unjudged |
| `clips <rig> <clip...> --out D --body ... [--rest rig]` | Every frame: per-axis joint limits, couplings (planted foot vs floor, clavicle lift ≥ 1° per 3° of arm raise above 30°), roll jump > 45°/frame, limb jump, arm/hand inside torso/hips, knee crossing, clip skeleton proportions vs character. | same |
| `twist <clip...> --out D [--rest rig]` | Forearm "candy-wrapper" twist: upperarm 60, lowerarm 20 (45 with twist bones), wrist 35, jump ≤ 30/frame. Animation-only FBX **needs** `--rest`. | same |
| `volume <rig> --out D` | Body volume/roundness report. Info only. | 0 |
| `sync [--from D:/UnrealProjects]` | Pulls the newest checker, limits and mistake list from the master repo. Run when the master changed. | 0 |

## Workflow
1. `model` on the rig. Fix every fail in the mesh/rig/weights, never by loosening limits.
2. Open the sheets at full size: front, side, back, top. Judge against `references/ANATOMY_MISTAKES.md`.
3. `clips` + `twist` on every clip the character plays (aim/hold poses too).
4. A warning or crash is **not** a pass. Exit 2 = unproven.
5. In the running app: 12 consecutive frames per action from the play camera and the side, full size, strict.
6. Fix in the clip (runtime may correct ≤ 5 cm / 10° per bone). A clip that fails two rounds is replaced, not patched.

## Common Mistakes
- Animation-only FBX without `--rest`: Blender builds rest from frame 0 and twist reads wrong. Always pass the skinned rig.
- Clamping a joint from the T-pose rest instead of the hanging neutral: bakes break arms. Stay within 5° of source unless a named limit needs it.
- Arms raised above the shoulder with no clavicle lift look dislocated even when every single joint passes.
- Calling it fixed from a distance check or one posed still. Look at full-size frames from the back and above too.
- Shared clothing steps that assume a T-pose shred sleeves on an A-pose body: check garments posed, not only at rest.
