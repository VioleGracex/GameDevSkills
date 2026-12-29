# Ring check: is this limb squashed?

`/ring-check <model> [clip] [arms|legs|both] [frame]`

```
python D:/UnrealProjects/.claude/skills/human-anatomy/ring-check/scripts/ring_check.py <model> [clip.fbx] [--limbs both] [--frame 60] [--action NAME]
```

## What to do
1. **Work out the files from the person's words.** "ring check the porter's arrest pose" means: find that character's rigged model and that clip in the game's `asset-library/` or `_work/`. Use the model the game plays now. Nothing named: use the character and clip this conversation is about.
2. **Run it.** It queues itself through `heavy_lock.py`; never wrap it in another. It only reads the files. Without `--frame` it looks through the whole clip and shows the worst frame. For a pose held at one moment (hands behind head), pass that `--frame`.
3. **Open the picture** (`rings_arms.jpg` / `rings_legs.jpg`) and judge it, then send it with SendUserFile and say in one or two lines which limb is squashed, at which frame.

## Whole body: stomach, chest and every clip at once
`python D:/UnrealProjects/.claude/skills/human-anatomy/ring-check/scripts/body_rings.py <model> [more models]` tests arms, legs, hips, stomach and chest in 16 hard poses and in every clip inside the file (about 40 s a body, queues itself). It writes `body_rings.jpg` (wireframe rings beside the plain skin) and all numbers to `<Game>/_work/ring_check/body/<model>/`. Limits per body part: `squish_limits.json`, reasons in `_reference/JOINT_LIMITS.md` ("How much squish is allowed"). Use it for a finished body; use the command above for one clip or one held pose. Red hip rings fold with the leg: judge them from the picture.

## Reading it
| Verdict | Meaning |
|---|---|
| **OK** (exit 0) | every ring keeps at least 70% of its size and roundness from the rest pose |
| **SQUASHED** (exit 1) | a red ring away from a joint: a real fault, unless the picture shows it only cuts into the armpit |
| **LOOK AT THE JOINT** (exit 0) | red only at a fold, or where the limb is cut open by the body. Often normal: compare with the picture |
| **NOT FULLY MEASURED** (exit 2) | some rings could not be cut. Not a pass |

Green 80% and up, orange 70 to 80%, red under 70% (limits: `_reference/JOINT_LIMITS.md`, "Body volume and roundness").
The rings do not check joint angles, clipping or hands: that is `../rom-check/GUIDE.md` and `../color-sheets/GUIDE.md`.

## Fixing a red ring, in this order
1. The pose, if a joint is past its limit (raised arm without the collarbone lifting is the usual cause).
2. The skin weights around that joint.
3. A corrective shape key driven in game (example: PriceOnYourHead `make_arrest_corrective.py`).

Then run the same command again and show before and after.

## Options and traps
- `--limbs arms` is the default. `--out DIR` changes the folder (default `<Game>/_work/ring_check/<name>/`).
- **Skirts, robes, capes** hide the limb, so those rings come back "unmeasured". Run again with `--skip <mesh or material name>`; the output lists the names. "No skin here at rest" after that means the hidden limb was removed from the model: nothing to measure, judge the clothes by eye.
- "bones not recognised": name them, `--map "upperarm_l=Bone12,lowerarm_l=Bone13"`.
- Several characters in one .blend: `--armature NAME`. Several clips in one file: `--action NAME`.
- The clip must be made for the same skeleton as the model. If it isn't, retarget first.
- Rest must be the rig's real bind pose. A model exported already posed gives false greens.
