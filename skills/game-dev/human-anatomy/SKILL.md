---
name: human-anatomy
description: "Anatomy check for 3D bodies: verify a character, hand, pose, animation clip, outfit or concept image. Load before making or judging any, or saying \"fixed\". Tools: colour sheets, ring check (squashed limbs), range of motion. First-person hands: fp-hand-posing."
argument-hint: "[sheets|rings|rom] <model, clip or picture>"
---

# Human anatomy: checks before you call it done

**All checks in one run:** `anatomy-check` skill (`/anatomy-check <model> [clips]`): range of motion, clip limits, twist, rings, colour sheets, clipping, flicker and hand grip, one report. Use the single tools below only while fixing.

Evidence and pictures for every line: `_reference/ANATOMY_MISTAKES.md` (89 rows of past faults, gallery in `_reference/anatomy_gallery/`). Open the matching section before starting the work, not after a rejection.
Workflow for any clip: `_reference/ANIMATION_PLAYBOOK.md` (lock base → clip catalogue search → retarget → layer fix → hand-key last). Search `_tools/clip_catalog/clip_search.py "<action> <species>"` before choosing a clip source.

## Which check to use (the three tools live in this skill's folder)
Read the rules below first, then open only the guide you need. Words typed after `/human-anatomy` pick the tool.

| You want to know | Tool | Guide |
|---|---|---|
| Is this clip, pose, grip or paired move right? Which limb goes into what? | **sheets**: each limb its own colour, many views, measured faults, red-pen fix list | `color-sheets/GUIDE.md` |
| Is an arm, leg, stomach or chest squashed when it bends? | **rings**: wireframe rings, green to red, worst frame found by itself | `ring-check/GUIDE.md` |
| Do the joints stay inside human limits, on the rig and in every clip? | **rom**: in `D:/UnrealProjects` the anatomy gate; in other projects the portable copy | `rom-check/GUIDE.md` |
| Is a 2D sprite, sheet, GIF, portrait or card right? | a separate skill for 2D | `human-anatomy-2d` |
| Hands and first-person grips | FP Hand Studio, a separate skill | `fp-hand-posing` |
| Which picture proves it? | camera spots and the worst frame, a separate skill | `evidence-shots` |

- **New or changed 3D clip:** rom, then sheets, then rings when an arm goes above the shoulder or a joint folds hard, then frames from the running game.
- **2D work:** use `human-anatomy-2d` instead. The degree limits below are for 3D bodies.
- **Other projects:** paths starting with `_reference/`, `_shared/`, `_tools/` or `.claude/` are inside `D:/UnrealProjects`.

**New games: the anatomy gate.** `python _tools/anatomy_gate.py` (`init`, `model`, `look`, `clips`, `ingame`, `status`) proves joint distances, range of motion, shoulder girdle and clip limits, and unlocks the hero code. Run it first; the checks below are what it cannot see. **Any game, gate or not:** run `model` on a new or changed body and `clips` on every new or changed clip before wiring it. Skipping it because "the game has no gate" or "it is a small change" is how every row from 83 on got through.

## Never skip, never invent a number (the two faults the person keeps finding, 16 Dec)
- **Every limit comes from a file:** `_reference/JOINT_LIMITS.md` (degrees, shoulder rhythm), `_shared/JointROM/joint_rom.json` (fingers, distances). Never type a limit, angle or offset from memory. If a value you need is not there, measure it on the live rig and add it there with its source.
- **Wrong values already caught** (do not repeat): collarbone frozen at 0 while the arm is overhead (row 89), forearm rolled 85 for palms-up (20 is the limit, row 83 SFS), wrists at 68-160 (60 max, row 86), arm length from the reference pose at 100x scale (row 53), finger rest 45 off after T-to-A (row 82), a female clip set on a male body (row 87).
- **A pass needs proof on the card:** paste the gate's `PASS` line (or the FAIL list you fixed) and name the sheets or frames you opened. "Looks fine", "0 torn edges" or a clean log is not a check: skin-stretch numbers stayed tiny on the dislocated shoulders in row 89.
- **Look where faults hide:** the back and straight above, at full range, not only the front and the play camera. Shoulder blades, armpits, elbows' outer side, wrists from the thumb side.

## The root causes behind most past faults
1. **Bone-axis guessing.** Fingers curled round a local axis (claws), mirrored rigs, reversed hands. Never assume a bone axis: take directions from joint *positions*, and check with a straight-above shot that the right hand reaches a target on the right.
2. **Offsets instead of fitting.** Props, hats, hand goals and clothes placed by typed offsets end up inside the body. Fit to measured bounds and test the meshes against each other at 0 cm.
3. **Wrong or shared clips.** A clip made for another weapon, sex or move (spell as kick, baton guard with empty hands, women in men's clips). Watch every clip before wiring it.
4. **Code that bends the body.** Bone scale, roll on one bone, world-space head pitch, IK reaching past the arm. Bodies are moved only within human joint limits (below).
5. **Judging in the wrong place.** Blender "0 intersections" and log checks passed while the game camera showed holes. Judge from full-size frames of the running game, from several sides.
6. **Patching a bad base.** Re-tuning angles on a crowd-grade mesh or a wrong rig (ExampleGame T-15, 600 min). After 2 failed rounds, replace the mesh, rig or clip; never patch a third time.
7. **Rig not locked before animating.** T vs A rest pose, facing, stray scale keys in clips, quaternion sign (`w >= 0`). Lock it once, record `RIG LOCKED` in the README, and never swap it mid-game (ExampleGame: 3 swaps, 710 min).
8. **Arm raised without the shoulder girdle.** An arm above shoulder height rotated on the upper-arm bone alone, with the clavicle frozen or dropping, plus upper-arm weights reaching over the shoulder blade and chest: the shoulder looks dislocated, a bulge rises on the back, a ramp runs from neck to elbow (row 89). Above 30 degrees of raise, the collarbone lifts 1 degree per 3 (about 30 at full overhead); the skin inside the shoulder joint belongs to the clavicle and spine.
9. **Runtime code fighting the clip.** IK or overlays correcting more than 5 cm or 10° cause pops and limb jumps (ExampleGame, ExampleGame). Fix the clip instead.

## ROM v2 (new games after the person approves it; `body_status` in joint_rom.json)
Existing games keep the limits below. New games whose `gate.json` has `"rom":"v2"` are judged per axis from `_shared/JointROM/joint_rom.json` (`body`, `segments`, `couplings`), summary in `_reference/JOINT_LIMITS.md` ("ROM v2 additions"). Key points when posing or keying:
- **Per axis, not cones:** e.g. hip flex 135 / ext 30, shoulder flex 150 / ext 65, wrist flex 85 / ext 75 / radial 25 / ulnar 35, elbow 155 with hyperextension 10.
- **Joints depend on each other:** hip flex <= 80 with the knee straight (hamstrings); hip ext <= 15 with the knee bent past 90; knee twist 2 deg straight up to 40 at 90 bend; ankle lift <= 20 with the knee straight; arm raised sideways past 100 is turned outward, never inward; a wrist flexed past 40 cannot hold a fist (fingers open); the thumb rolls as it moves across the palm, never through the index.
- **Arms:** a hand behind the back has the arm turned in (never out more than 20); a long forward or overhead reach brings the collarbone forward (>= 5, normally 10-15); with the elbow straight and fingers closed the wrist bends back at most 60.
- **Feet:** a planted foot never goes below the floor; only the shin leans over it, the heel lifts on the ball, or it rolls onto one edge. Full ankle ranges are for a lifted foot only. No foot, toe, knee or hand joint more than 3 cm below the floor (kneel and crawl on it, never through it).
- **Chains spread the bend:** one spine bone <= 40, one neck bone <= 50; toes <= 75 up; eyes <= 35 (25 up); jaw <= 30.
- **Speed:** a bone turns <= 1000 deg/s (2500 in throw/punch/kick clips); faster is a pop.
- **Self-contact:** wrist never inside the head, ankle never through the other shin, arms never deep in the torso.
- `anatomy_gate.py clips` enforces all of the above for v2 games; FP Hand Studio does with `FPHS_ROM=v2`.

## Joint limits (fail if exceeded in any frame; the numbers live in `_shared/AnatomyQA` `FPFXAnatomyQAConfig`)
- Shoulder roll <= 90°, wrist roll <= 75°, no roll jump > 45° in one frame; roll spread over twist bones.
- **Shoulder rhythm:** arm raised E° from hanging → clavicle lifts `(E - 30) / 5`° (18 at 120, 30 at full overhead), a little forward when reaching forward; never frozen or dropping above 110°. Upper-arm swing alone <= 120°. Upper-arm skin weights stop within 25% of the collarbone length inside the shoulder joint. The same applies to IK, aim offsets and hand-keyed poses, not only clips.
- Forearm (lowerarm) twist <= 20° on rigs without twist bones (45° split over twist bones): palms-up/down comes from the shoulder and wrist, never piled on the forearm. Every exported clip passes `_tools/twist_check.py --rest <skinned rig>` (TWIST-OK; limits = JOINT_LIMITS.md) before anyone looks at it (SFS elbow spiral, row 83).
- Elbows and knees bend one way only; held items keep both elbows visibly bent (hand target <= 90% of shoulder-to-wrist reach).
- Head relative to the chest: <= 50° back, <= 40° chin down, <= 40° tilt, <= 85° turn. Never set head pitch in world space.
- Limbs keep their volume: every mid-limb ring keeps >= 70% of its rest area and roundness in every pose (`anatomy_gate.py model`, `volume_check.py`); a pinched armpit or flattened thigh is a weights fault, never a clip one.
- Bone scale stays 1.0 (or uniform <= 1.18 for a stylised hit). Never scale one axis.
- Planted foot moves < 2 cm while in contact; standing foot within 1 cm of the floor.
- Limb never moves > 25 cm in one frame. Hit reach <= the real limb length (sweep the bone path).
- No self-intersection: no limb capsule inside another body capsule (arm into torso, hand into back, forearm into thigh) unless the card asks for contact.
- A held prop stays >= 1 cm clear of the torso, head and both arms, including the arm that holds it.
- Balance: in every held standing pose the centre of mass is over the support polygon (feet); outside it only mid-step or mid-fall.
- Additive clips are only ever played as additive (a full-pose play crumples the body).
- **Waist, when an upper-body clip plays over other legs (lock-on, aim, guard, strike on the move):** chest against hips <= 45°, 35° on the move, measured on the mixed pose, never on each clip alone. Hips give first (<= 20°), then the chest, eyes stay on the target. Look from behind and from straight above. Full rule in `_reference/rules/ANIMATION_RULES.md`, "The waist has a limit".

## Checklist by kind of work

**Generated concept image (mf-bei, any image AI).** Put this sentence in every prompt: *"Anatomically correct human: two arms, two legs, five fingers per hand, every limb attached, natural joint angles and limb lengths, symmetric body, same anatomy in every view; held objects gripped by the fingers, never fused with or passing through the hand or body."* Reject an image with any limb, finger or grip fault before measuring it. Remake flat 2D sheets as a 3D-render turnaround first.

**Choosing a body.** Artist-made, > 10k tris, a real face (mouth, eyelids, glossy eyes), distinct per character, the right age, sex and build. Judge candidates *moving*, never in a T-pose. No mannequin or stock muscle body visible.

**Range of motion first (always, any jointed 3D model).** Bend every joint to rest, half and full range (arms with the collarbone moving, as the gate's `shoulder_up`/`shoulder_overhead` sheets do) and look from 4 sides before any clip and after any armour, clothes or rig change: pivot at the joint centre (<= 1 cm off), no plate covering or overrunning the joint, no gap, tear or clipping (row 86). Then measure wrist, elbow and knee angles in every clip.

**Import and rig.** Facing measured from the rig (knee poles); armature modifier kept; cm units with a real root; every vertex skin-weighted (no spikes); feet parented to calves, not root IK targets.

**Hands and fingers.** First-person hands and held grips: only through FP Hand Studio (`fp-hand-posing`) or keys inside JOINT_LIMITS checked by it; never typed finger angles. A bad studio result is fixed in the studio, not worked around (row 84). Curl from joint-position directions (use `_library/Reuse/ExampleGame/Tools/bl_fingers.py`). Render both hands from front, back, outside, top and below: no claws, no bent-back fingers, no broken wrists, thumbs forward, fingers closed in strikes.

**Held props and weapons.** Pivot at the grip, attached to the hand socket, hand posed around the prop's real bounds. Thin objects gripped by an edge. Two-handed: both hands on their grip points, forearms never cross, left hand <= 9 cm off the handle. 0.00 cm weapon-vs-body/floor/limb test on every clip; weapon never rotates > 55° in one frame; muzzle >= 24 cm from the head; a dying holder drops its weapon through `_shared/LooseItems` (`ground-check` skill, last section), never a corpse holding it through the floor. Thrown or fired things leave from the hand.

**Clips and blends.** Watch 12 frames at 30 fps of each clip in game. Whole-body strikes (not upper body over running legs). Stride measured per clip, play rate = speed / stride. Clips start and end on the stance's guard pose; blend 0.14-0.3 s; upper-body layer from spine_02. Hand goals in front of the body, never inside it. Separate male and female clip sets, and check each clip fits this body type before choosing it (see below).

**Clip body type matches the character (person's rule, 13 Dec).** Before choosing a clip, check it was made for this body: a woman's clip (narrow, crossing walk; arms close in; hip sway) on a man's broader body sends the elbows into the torso, crosses the knees and breaks joints, and a man's clip on a slim woman swings the arms wide of the body. Search with the body in the words (`clip_search.py "male walk"`, which marks each `BODY: female/male clip` and ranks the other kind down), use one clip set per body type, and never share a set between men and women. On a skeleton swap or retarget, the clip skeleton's proportions must match the character: `anatomy_gate.py clips` now fails a clip whose skeleton has other shoulder-to-hip proportions, an elbow, forearm or hand more than 30% deep into the torso or hips, or knees that cross. Fix by picking the clip set for this build or re-proportioning the skeleton, never by patching joints.

**Clothes.** Use characters an artist already dressed. If a layer must be made: 2-6 mm gap at contact, weights copied and smoothed 3+ times, body faces under cloth deleted (2-3 cm overlap at openings), sleeves continuous from the shoulder, no anatomy showing through, judged only in the game camera.

**Head and face.** Headwear on the skull, hair compressed under it; hair vs headwear tested over idle and walk. Look and fire origins on an eye or face socket, never the neck. Blinks every 2-6 s.

**Second harvest (rows 53-78; animals and creatures too).**
- Arm length and reach come from *live* bones in the game, never the reference pose (a 100x import scale put crates over a head). Carried items sit at belly height, tops below the chin, elbows 58-80°.
- Hand vs grip mesh in every hold frame from 6 ortho views + 3/4: overlap <= 1 mm, gap <= 4 mm. A glove is never a slab; a ledger line saying "fingers curled" is not proof, the frame is.
- An item never moves before the hands close on it. Hold rotation never flips (<= 90° from the nearest side). An item that looks the same both ways is taken as it lies: never turned 180° to match one rotation. Re-solve grips after any prop, vehicle or mesh swap.
- Idle and additive layers never move a holding arm. A pose that keeps a hold (crouch, lean) keeps the hands outside the torso, or it is dropped.
- First-person arms: nothing inside the near clip, sleeves two-sided, finger skin in the weapon <= 0.3 cm, the first-person rig hidden on every non-play camera (one body only).
- Locomotion is picked from real ground speed, never the wanted state; log anyone moving > 40 cm/s with no walk clip. Clips carry no pelvis translation that sinks the body. Every spawn and corpse is floor-traced.
- Every state change watched as 12 frames at 30 fps: no held last frame through a jump, no bind pose for a missing clip (fall back to the nearest one), falls happen at once.
- After a stand-in is replaced, delete its offsets and squash code and re-shoot every attachment front and side. Fail on any bone-name lookup miss.
- Neck <= 17°, head <= 13°, cant <= 11° from the torso when aiming; the head looks around, never fixed for the whole run.
- Lost-limb, knock-out and death states keep every bone out of walls (sphere per bone) and have their own pose.
- Creature collision covers the mesh's half-length at its in-game scale; wings and tails never cross the body or the play lane.

## Squash and shoulder checks (person, 21 Dec: "add this in set of anatomy skills to check squashes")
- **Rings in wireframe:** `ring-check/GUIDE.md` in this folder (`/ring-check <model> [clip]`, arms and legs, .blend/.fbx/.glb). Older single-pose version: `blender -b <posed.blend> -P _tools/anatomy_gate/ring_wire_check.py -- <out> [frame]`. Every ring keeps >= 70% of its rest size and flatness (green >= 80%). Run it on each held pose with an arm above the shoulder or a hard fold; show the person the before/after sheet.
- **Bones over the skin:** `_tools/anatomy_gate/bones_overlay.py`, same call. A "dislocated" shoulder is usually the shoulder joint not rising: its lift measured in the chest frame (spine_03) must reach `(E - 30) / 5` (JOINT_LIMITS shoulder rhythm). A lift about the world axis or the clavicle bone's own axis reads high on paper and low on screen.
- **Fix order:** pose (clavicle in the chest frame) → weights → corrective shape key `CR_*`, faded in by game code with the clip.

## Different builds, different range (person, 26 Dec: "dont forget they are different races")
- **Never play one slim person's deep bends on every body.** Before a squat, landing, roll or run goes on a short, broad or fat body, measure how far its knee folds before the calf sinks into the thigh, and cap the clip there (`_reference/JOINT_LIMITS.md`, "Thick, short legs fold less"; code `knee_room.py`). A short broad race crouches less deep.
- **A bulge or torn cloth edge behind a bent knee** is first a bend that is too deep for that body, then weights, then mesh. Check the mesh too (edges used 3 times, long thin triangles), but do not start there.
- **Look at the knee fold** of every build from outside, behind and in front in the landing, the highest heel of the run and the roll: the calf rests against the thigh, cloth hem whole, no thigh showing through the front of the shin.
- **Knee, calf, foot at rest:** kneecap about half the knee's width with its lower tip at the joint; inner calf head lower and heavier than the outer, then a clear narrowing to the heel tendon; instep falls to the toe roots without a ledge; big toe about twice the second, tips in a curve (rows 101, 102).

## How to judge (required before saying "fixed")
Load the `evidence-shots` skill first: it says which frame (the measured worst one), where the camera goes for each fault (grazing along the contact surface, ankle height for feet, five sides for hands) and which shots prove nothing.
1. Full-size frames from the running game: play camera, face close-up, three-quarter, side, back, straight above, plus a hand close-up from the side and front. Never thumbnails.
2. 12 consecutive frames at 30 fps of each action and transition.
3. Review those frames yourself as a strict outsider who has not seen the code (no subagents unless the person asks, per CLAUDE.md): go joint by joint (shoulder, collarbone, shoulder blade, armpit, elbow, wrist, fingers, hip, knee, ankle) and write one line per joint on the card. Fix everything you would reject, re-shoot, look again until nothing is found.
4. Every game with a human body stamps the shared anatomy checks and runs them in autoplay: `python _tools/stamp_kit.py <Game> <Prefix> AnatomyQA`, wiring in `_shared/AnatomyQA/README.md` (about 10 minutes). They log `QA-VIOLATION` for limb jumps, turn snaps, joint roll, head bend, knees or elbows bending backwards, limb stretch, arm through the torso, foot slide and sink, grip, reach and props through the body. A run with any of them is not done. Fingers, clothes, hair and faces still need step 3.
5. A check log with any warning is "not verified". Never mark a row verified while it lists warnings.

## When the person rejects something new
Add a row to `_reference/ANATOMY_MISTAKES.md` (mistake, cause, check, fix) and copy one before/after picture into `_reference/anatomy_gallery/` named `<NN>_<what>_<BEFORE|AFTER>_<GAME>.jpg`. If the fix is a general rule, add a line here too.

## Full description (for search)
The one 3D anatomy skill (2D sprites and art: human-anatomy-2d). Load when the person types /human-anatomy, or before making, changing or judging any human, humanoid or creature body, face, hand, pose, animation clip, IK, held prop or weapon, outfit or concept image of a body, and before writing "fixed" about any of them. Holds every fault already rejected (claw fingers, props through palms, twisted arms, dislocated shoulders, sliding feet, clothes clipping) and three tools - flat colour sheets with red-pen fix lists, ring check for squashed limbs, and range-of-motion and clip checks against sourced joint limits. First-person hands and grips are made in fp-hand-posing.
