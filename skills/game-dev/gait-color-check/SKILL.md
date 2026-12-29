---
name: gait-color-check
description: "Check a 2D walk or run cycle: sliding feet, stiff or wrong leg order, bounce."
---

# Gait colour check

In one colour, a wrong leg hides behind the right one. Paint each limb its own colour, and measure.
The script finds faults; **the eye decides**. For anatomy, faces and other clips use `human-anatomy-2d`.

| Part | Near side | Far side |
|---|---|---|
| Arm: upper, lower, hand | blues, dark to light | reds, dark to light |
| Leg: thigh, shin, boot | greens, dark to light | oranges, dark to light |
| Head and body | light grey | |

Exact colours: `KEY` in `scripts/gait_check.py`. Building a cycle or unsure what is right: read `references/walk_run_rules.md`.

## Run it (needs Python with numpy and Pillow)
```
python S/gait_check.py joints cycle.json [--frames DIR] --out sheet.png                        best: real joints from a rig
python S/gait_check.py colors DIR --gait walk|run --ground Y [--stride PX] [--flip] --out sheet.png    painted frames only
python S/gait_check.py selftest                                                                after any change to the script
```
`S` is this skill's `scripts` folder. Exit code 1 means faults.

- **joints** (a rig, code or Spine): write out the points the rig really draws, one full cycle in place, facing right, y down:
  `{"gait": "walk", "ground": 80, "stride": 41, "height": 59, "frames": [{"near": {"shoulder": [x,y], "elbow": .., "hand": .., "hip": .., "knee": .., "ankle": .., "heel": .., "toe": ..}, "far": {..}}]}`
  `stride` = pixels the game moves the figure in one cycle. Take it from the game, or sliding is only checked against itself.
- **colors** (hand-drawn frames): one PNG per frame, limbs in the exact key colours, no soft edges. Rougher: hidden far limbs are skipped.

## Steps
1. Paint or export the cycle in colours. Run the check.
2. Open the sheet and look at it: numbered frames, joints, paths of feet, knees and hands.
3. Fix faults in this order: SLIDES, STRETCHES and LEG TOO SHORT, SAME SIDE, BOB TIMING, then the rest. One often causes the next.
4. Run again until 0 faults. Notes are hints: small big-headed figures bend their knees more than real people.
5. **Look at the real drawing in its clothes, enlarged, then moving in the game.** The script cannot see a knee poking through a skirt, a hem that swells like a belly, or a dull walk.

## What a fault usually means
| Fault | Usual cause |
|---|---|
| SLIDES | Game speed and stride differ; or the foot lifts too late, just after a frame starts: lift it earlier |
| STRETCHES | Leg length worked out from the bouncing hip: fix it once from the standing hip |
| LEG TOO SHORT | Step too long or bounce too high for the leg: shorter step, a little hip turn, less bounce |
| SAME SIDE | Arm half a cycle off |
| STIFF ARM, ELBOW / KNEE WRONG WAY | No bend, or the bend has the wrong sign |
| BOB TIMING | Bounce shifted, or rounded to whole pixels: check it after rounding |
| NO FLIGHT, BOTH DOWN | The run keeps a foot down too long (over about 40%) |
| FLOATS, SINKS, FOOTFALL | Ground line wrong, or the foot path does not reach it |
| LIMPS, JUMPS, STUTTERS, OFF BALANCE | The two halves differ, one frame is out of place, or the feet are not centred under the hips |

## In clothes: what the coloured limbs cannot show
- The hip joint sits **inside the trousers, below the belt**. A thigh that starts at the waist looks like a knee growing out of the stomach.
- Paint out the old legs completely. Nothing painted may stay in front of a leg that moves (frozen trouser halves, a coat corner that looks like a knee).
- Coat and skirt hems hang down and swing a little. They never bulge forward over a knee.
- The arm takes its colours from the drawing next to the shoulder, never from a colour table. Cover the dark patch where the old arm was cut off.
- Shoes are the same size, height and colour as in the standing picture, and standing uses the drawn legs, never a frame of the walk.
- Convert once, straight to game size: each new pixel takes the most common colour, never an average. Averaging twice makes people blurry.
- Always put standing, walking and the approved drawing side by side.

## Limits
Side view only. One humanoid with two arms and two legs. Not for front or back views, animals, sneaking or injured walks.

## Full description (for search)
Check a 2D walk or run cycle by painting each limb its own colour and measuring it - sliding feet, arm and leg of the same side swinging together, legs that change length, wrong bounce, knees bending the wrong way, limps, a run with no air time. Load before making, changing or approving any 2D walk or run (pixel art, sprite sheet, cut-out or code rig), and when someone says a walk looks stiff, slides, drags its feet or looks weird.
