# Anatomy colour sheets

> Camera angles and the worst-frame rule for both these sheets and in-game proof shots: `evidence-shots` skill.

## Overview
Grey renders hide which arm is which and where a limb enters a body. This tool renders the clip in fixed flat colours from
several views at once, measures the faults it can, and turns every fault into a red circle with a numbered label.
Pipeline: **job file -> `run.py inspect` (check the rig map) -> `run.py render` (sheets + measured marks) -> judge every tile
-> manual marks -> `annotate.py draw` -> fix -> render again until the sheet has no marks.**

## Modes (pick one; say which in the report)
| Mode | When | What you do |
|---|---|---|
| **low** | one small clip fix | The changed phase only, `body` area, 3 frames incl. contact, 2 views. |
| **default** | any new or changed clip, grip or held prop | Every phase, `hands` + `body` areas (+ `legs` if feet move), contact and end frames. |
| **intense** | before a finished build, paired moves, after feedback on anatomy | Every phase and area, every frame of contact windows, x-ray on all views, two-character checks, real props (no stand-ins). |

## Still pictures and static poses (not everything is an animation)
- **A static pose in a .blend / FBX / glTF** (a posed model, a held prop, an outfit check): leave `actions` out of the phase.
  The file's own pose at its current frame is coloured, measured and rendered like any frame (`"frames"` optional).
- **Any picture** (game screenshot, concept art, a render, a screenshot someone sent): no Blender needed. Judge it at full
  size with `references/checklist.md`, write marks in image pixels (`{"text": "...", "at": [x, y], "r": 50}` or
  `"box": [x0, y0, x1, y1]`), then
  `python $S/scripts/annotate.py draw --image --sheet shot.png --manual shot.marks.json --output shot_issues.png`
  (writes the red-pen PNG and the numbered fix list `shot_issues.md`).

## Dependencies
- **Blender 4.2+ (5.x tested)**, run in the background by `run.py` (it finds Blender itself).
- **Pillow** for `annotate.py` (`pip install pillow`).
- **Scope: analysis only.** This skill finds and marks mistakes; it never edits rigs, poses or clips. Fixing belongs to
  whatever anatomy, rigging or animation skills and tools the project uses; their joint limits can be passed in `limits`.
  If the project runs heavy jobs through a queue or lock tool, pass it with `--prefix`.

## Quick start
```
S=D:/UnrealProjects/.claude/skills/human-anatomy/color-sheets
cp $S/config_example.json job.json            # fill in files, characters, phases (see references/config.md)
python $S/scripts/run.py inspect --config job.json                       # rig_map.json: every bone's side and segment
python $S/scripts/run.py render  --config job.json [--prefix "..."]     # sheets, *.marks.json, findings.json
python $S/scripts/annotate.py draw --sheet out/2_hold_hands.jpg --marks out/2_hold_hands.marks.json \
       --manual out/2_hold_hands.manual.json --output out/2_hold_hands_issues.png
```

## Utility scripts
| Command | Does | Writes |
|---|---|---|
| `run.py inspect --config J` | loads files, classifies every bone | `out/rig_map.json`; prints segment counts per side |
| `run.py render --config J [--blender P] [--prefix CMD]` | colours, renders every phase x area, measures each frame | `out/<phase>_<area>.jpg`, `.marks.json`, `findings.json`, `blender_render.log` |
| `annotate.py tile --sheet S --marks M --col C --row R --output P` | crops one tile at full size to judge it | PNG |
| `annotate.py draw --sheet S --marks M [--manual M2] [--drop-kind K..] --output P` | merges auto + manual marks, numbers each distinct fault once, places labels in free space with arrows | `P` and `P.md` (fix list table) |
Exit code 1 and an `ERROR:` line on any failure (missing action, bone, Blender, non-ASCII out path).

## Workflow
1. **Job file.** One entry per character (the first is the hero, coloured; others grey), the props (mesh name parts, or
   `prop_standins` for a prop that is only a bone), and one entry per **phase** of the move (approach, grip, lift, put
   away...) with 3-6 frames that include the contact frames and the last frame (`"end"`). Areas per phase: `hands`
   (focus `Hero:@hand_L` + `Hero:@hand_R`, scale ~0.7, views behind/left/right/above, x-ray above), `legs`
   (focus `@spine`, offset down, scale ~1.3), `body` (whole, x-ray). Add `held` for each prop that must stay in the hand.
2. **Inspect.** Open `rig_map.json`: hands, forearms, upper arms, thighs, shins, feet must each be L or R. Fix any wrong
   bone with `bone_overrides` (`"bone": ["L","hand"]`). A wrong map gives wrong colours and false findings.
3. **Render.** Read the `FINDINGS` counts. A finding is only a lead: open the tile.
4. **Judge every tile yourself at full size** (`annotate.py tile`), with `references/checklist.md`. Measured faults miss
   what only eyes see: claw or splayed fingers, chicken-wing elbows, a shoulder yanked back, an arm hidden behind the
   torso, a twisted grip, a pose that reads wrong. Write those into `<sheet>.manual.json` (tile + point, see config.md).
   Drop false auto kinds with `--drop-kind` and say why in the fix list.
5. **Annotate** and hand on the PNG plus the `.md` fix list (number, fault, where seen).
6. **Re-check after any fix:** render the same job file again; the clip passes only when a sheet has no marks left.

## Common mistakes
- **Reading "no marks" as a full pass:** the sheets do not measure forearm twist or a knee bending backwards (tested 29 Dec: a forearm
  twisted 143 degrees got no mark). Run `../rom-check/GUIDE.md` on the clip first; it measures both.
- **Non-ASCII output path:** Blender cannot write it on some Windows machines; keep `out` ASCII.
- **Trusting the counts:** an open armour shell or a cape can still give a false `limb_in_body`; a finger 3 cm into a
  collar is real. Look at the tile before writing "fixed" or "false".
- **Wrong facing:** views follow the hero's forward axis (default -Y, Blender convention). If "left" shows the right arm,
  set `forward_axis` (e.g. `[0, 1, 0]` for +Y-facing imports).
- **Too few frames:** contact begins and ends between keyframes; include the first and last contact frame.
- **Props as bones only:** no mesh means no gold prop and no contact check; add a `prop_standins` entry.

## In the games folder
Pass `--prefix "python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> --"`. Set `out` to `<Game>/Review/v1/color_sheets/<move>`,
draw the annotated copy as `<sheet>_issues.png`, list the move in `<Game>/Docs/v1/color_sheets.md`
(Move | Clip file | Sheet | False marks | Judged), then `python _tools/v1_gate.py <Game> run colorsheet` (gate item AN-11).

**A move that touches something is rendered with that thing:** load the real item in `prop_files` or the other character as the second entry in `characters`. A hold without its item, or a grab without its victim, is refused by gate item AN-13 (`Docs/v1/grips.md`).
