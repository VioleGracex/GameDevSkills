---
name: anatomy-check
description: "Ultimate anatomy check: every check in ONE run with one report and fix list: rings, colour sheets, clipping, range of motion, twist, clip limits, flicker, hand grip. Run on any finished or changed 3D character, clip or grip. Also a Blender panel."
---

# Anatomy check: everything in one run

One command runs every anatomy tool we have on one character and writes one page with a verdict per check, one numbered fix list and every picture.

```
python D:/UnrealProjects/.claude/skills/anatomy-check/scripts/anatomy_check.py <model.blend|.fbx|.glb> [clip.fbx ...] [--prop Sword --grip hold]
```

It waits for its place in the heavy queue by itself: never wrap it in `heavy_lock.py`. Result: `<Game>/_work/anatomy_check/<model>/report.html` and `summary.json`.

| Check (`--only` name) | Tool it runs |
|---|---|
| `range` Range of motion | `_tools/anatomy_gate/joint_check.py model` |
| `clips` Clips inside joint limits, body parts through each other | `joint_check.py clips` |
| `twist` Arm and wrist twist | `_tools/twist_check.py` |
| `rings` Squashed limbs | `human-anatomy/ring-check` (`body_rings`) |
| `flicker` Surfaces that flicker or cut through | `_tools/zfight/zfight_check.py` |
| `color` Colour sheets and mesh clipping, red circles | `human-anatomy/color-sheets` |
| `hands` Grip on the held item | FP Hand Studio `fp_hand_audit_sheet.py` |

## Verdicts
- **PASS:** it ran and found nothing.
- **FAIL:** over a limit. Fix it.
- **LOOK:** measured, but these tools can be wrong on layered clothes. Open the picture and decide.
- **NOT CHECKED:** it crashed, timed out or could not read the model. Never report this as a pass; say what is missing.
- **NOT NEEDED:** nothing there to check (no clip, no held item).

The whole result is only as good as its worst line. Exit code 0 = all clear, 1 = faults, 2 = something was not checked.

## After the run
1. Read the fix list, then open **every** picture at full size. The tools do not see clawed fingers, chicken-wing elbows, a twisted grip or a pose that reads wrong (`human-anatomy` has the list).
2. Fix in this order: pose or clip, then skin weights, then a corrective shape.
3. Run the same command again until it is clean. `--only rings,color` is fine while fixing; the last run is always the full one.
4. It does not replace the anatomy gate (`_tools/anatomy_gate.py`) or a look in the running game: cloth, IK and blends only exist there.

## Run only some parts
`--only rom` · `--only grip` · `--only rings,color` · `--skip hands`. Groups: `clipping` (clips, color, flicker, hands), `motion` (clips, twist, rings, color), `body` (range, rings, color, flicker). A partial run says so in its report and never counts as the full check. A wrong name stops with the list of names.
`--full`: colour sheets of every clip and 9 grip moments per clip. Slow: before a review or release. Without it the colour check says LOOK when clips were left out of the pictures.

## Options
- `--body human|arms|other`: taken from the game's gate file when it lists the character, else human. Say it for first-person arms, an animal or a machine: an animal checked as a human gives false faults. `other` needs `--joints spec.json` for the range of motion.
- `--prop NAME` (repeat it), `--side l|r|b`, `--grip hold|pinch`: only when it does not find the item by itself.
- `--actions "Idle,Walk"`: only these clips. `--pictures 0`: colour sheets for every clip (default: the 6 worst). Grips are checked at the first, middle and last frame of each clip.
- Limits: a game with a gate file keeps the version it was approved with, everything else uses v2. Never type a limit here; they live in `_reference/JOINT_LIMITS.md`, `_shared/JointROM/joint_rom.json` and `squish_limits.json`.

## Known limits
- A head turned far to the side can be read as a sideways tilt, and a bird's toes as fingers (use `--body other`). Look at the picture before fixing.
- First-person arms often rest with bent wrists, so their twist is only LOOK.
- A clip file without a body in it has a posed frame as its rest pose. The run copies its real poses onto the model and says so. Reports made with 1.0.0 on such files are wrong: run them again.
- Animals and machines (`--body other`): joints that come apart, change size or snap are judged. How far each joint may bend is not, so "Clips inside joint limits" never says PASS: judge the pictures.
- A game keeps the limits it was approved with (`Docs/anatomy/gate.json`), also from an archive drive.
- Rigs with control bones are copied to plain keys first. The run stops if the copy is not exact.
- Not in the run: limb volume, bones over the skin, speed and timing of hand clips, balance and aim. They keep their own tools (`human-anatomy`, `fp-hand-posing`).

## In Blender
Panel: 3D view, `N` key, tab **Anatomy**, button **Check everything**. Open "Choose checks" to tick parts, or press the play button beside one. It checks a copy, so work can go on. Clicking a line in the list goes to that clip and frame and selects the bone.
Install or update: `python D:/UnrealProjects/.claude/skills/anatomy-check/addon/install_addon.py`, then tick "Anatomy Check" in Edit > Preferences > Add-ons.

## Hooks (Claude Code)
`python hooks/install_hooks.py <project folder>` adds two hooks to the project's `.claude/settings.json` and keeps the ones already there. `--remove` takes them out.
- **New file:** when a command writes a rigged `.fbx` or `.glb`, Claude is told which check to run. Plain props are ignored.
- **Before ending:** Claude is stopped once if this session changed a character or clip that was never checked, or ran the check and opened none of its pictures.

Each file version is mentioned once. Not covered: `.blend` files, files in `_work` or `Temp` folders, and files written by a script that never names them.

## On another computer
Copy the folders `anatomy-check` and `human-anatomy` next to each other into `.claude/skills/`. Needs Python 3.10+ with Pillow and numpy, and Blender 5 (or set `BLENDER_EXE`). The hand check needs FP Hand Studio: set `FPHS_STUDIO_DIR` to its folder, else that one line says NOT CHECKED. Then run `addon/install_addon.py` for the panel.
