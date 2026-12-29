# Joint limits for every bone edit (retarget, IK, hand-keying, code)

User rule, repeated many times. Any tool that rotates a bone keeps it inside human range of motion. A pose outside these limits is a bug, even if it came from a library clip.

## Limits (degrees, per axis, from the anatomical neutral)
**One source:** `_shared/JointROM/joint_rom.json` -> `body` (citations per joint there). `anatomy_gate.py clips`
(`joint_check.py` via `_shared/JointROM/body_rom.py`), FP Hand Studio (`hand_kinematics.py`, wrist and elbow) read it;
this table and `_shared/AnatomyQA/PFXAnatomyQA.h` copy it. Change a number there first, then here.
Neutral: standing, arms hanging, palms to the thighs, feet forward. **Pose** = active normal ROM (AAOS 1965 / Greene &
Heckman 1994), what posing tools use. **Limit** = hard stop the gate refuses (passive end range for clips). Each joint is
an ellipse per quadrant: a pure movement meets its own number exactly (no isotropic cones: a 110 cone let a leg go 105
back, clinical 30). Rotation is signed.

| Joint (bone, against) | Pose | Limit | Sources |
|---|---|---|---|
| cervical (head + neck, against spine top) | flex 45 / ext 45 / lat 45 / rot 60 | 60 / 75 / 45 / 80 | AAOS; Youdas 1992 |
| thoracolumbar (top spine, against pelvis) | flex 80 / ext 25 / lat 35 / rot 45 | 90 / 30 / 35 / 45 | AAOS; Norkin & White |
| clavicle | elev 30 / dep 5 / prot 15 / retr 15 | 35 / 10 / 20 / 20 | Inman 1944 |
| shoulder (upperarm, against clavicle) | flex 120 / ext 60 / abd 120 / add 30 / ER 90 / IR 70 | 150 / 65 / 150 / 45 / 90 / 80 | AAOS totals 180/60/180; Inman 2:1 rhythm (180 minus the 30 collarbone lift) |
| elbow (lowerarm) | flex 145 / hyperext 0 / side 5 / twist 20 | 155 / 10 / 10 / 20 (45 with twist bones) | AAOS 0-150; Soucie 2011 adult F 150, hyperext 4.7 |
| forearm pron / sup (from thumb-up) | 80 / 80 | 85 / 95 | AAOS; Soucie 2011 sup 91 |
| wrist (hand, against lowerarm) | flex 80 / ext 70 / radial 20 / ulnar 30 (held grip 15) | 85 / 75 / 25 / 35; roll 35 (60 with twist bones) | AAOS; roll = rig skin cap |
| hip (thigh, against pelvis) | flex 120 / ext 30 / abd 45 / add 30 / ER 45 / IR 45 | 135 / 30 / 50 / 30 / 50 / 45 | AAOS; Soucie 2011 flex 130-134, ext 17-18 |
| knee (calf) | flex 135 / hyperext 0 / side 5 / twist 8 | 160 / 10 / 10 / 8 | AAOS 0-135; Soucie 2011 138-142; Hemmerich 2006 squat 157 +-6 |
| ankle (foot, against calf) | dorsi 20 / plantar 50 / inv 35 / ev 15 / abd 10 / add 20 | 40 / 65 / 35 / 20 / 15 / 25 | AAOS; Soucie 2011 plantar 55-62; Bennell 1998 loaded lunge |

The pelvis against the root is whole-body facing, not a joint: it is not limited. Old flat numbers (upperarm 120 swing
/ 60 twist, thigh 110, calf 145-150, foot 45, neck 30, head 35) are gone; spine and neck are now judged as chains.

## Shoulder rhythm: the collarbone moves with the arm (person, 16 Dec: "dislocation, weird shoulder blades")
A real arm never rises above shoulder height from the shoulder joint alone. The shoulder blade turns up and the collarbone lifts with it.
- **Rule (scapulohumeral rhythm, about 2:1):** for an arm raised E degrees from hanging, the first 30 come from the shoulder joint. Above that, the clavicle lifts `(E - 30) / 5` degrees (about 18 at 120, 24 at 150, 30 at full overhead) and slides forward a little when the arm reaches forward. The upper arm takes the rest.
- **Fails:** an arm above 110 with the clavicle lifting less than about a third of that (`anatomy_gate.py clips` reports `collarbone lifts only N`), a clavicle that *drops* while the arm rises, or a rig with no clavicle bones.
- **Weights:** the upper-arm bone owns only the arm and the deltoid cap. Skin more than 25% of the collarbone's length inside the shoulder joint (shoulder blade, trapezius, upper chest) belongs to clavicle and spine_03, smoothed 3+ times. Upper-arm weights on the back make a bulge over the blade, and on the chest a "wing", the moment the arm lifts (`anatomy_gate.py model` fails it).
- **Look:** judge shoulder_up and shoulder_overhead from the **back** and from **above**: the shoulder line rises toward the ears in a smooth curve, the armpit hollows, the blades turn outward, and no ramp runs from neck to elbow.
- **Code and IK:** an IK or aim that lifts a hand above the head also lifts the clavicle by the same rule. Never fix it by pushing the upper arm further.

## Fingers and thumb (degrees; numbers live in `_shared/JointROM/joint_rom.json`, read by FP Hand Studio)
| Joint | Pose range | Hard limit | Notes |
|---|---|---|---|
| finger MCP flex | -10 .. 90 (pinky 95) | -20 .. 95 | flexion of the proximal phalanx (AAOS 0-90; pooled mean 80-87) |
| finger MCP spread | 20 straight, 3 at 90 flex | 25 | from the finger's neutral parallel ray; collateral ligaments lock it in flexion |
| finger MCP axial | coupled only: index +8, middle 0, ring -6, pinky -12 at 90 flex (scaled) | coupled +-5; passive pron 10 / sup 20 | makes flexed fingers converge on the scaphoid tubercle (cascade sign); never free twist |
| finger PIP | 0 .. 100 | -2 .. 105 | hinge only, no side bend or twist |
| finger DIP | -5 .. 80 | -8 .. 90 | hinge only |
| thumb CMC | palmar abd 60 / radial abd 60 / retro 30 (cone 65 = their envelope), roll -10 .. 55 | 70 / 70 / 35, cone 70, roll -15 .. 60 | palmar 61, radial 63, retro 31 (100 adults, 2020) |
| thumb MCP | 0 .. 55 | -5 .. 60 | AAOS 0-50 |
| thumb IP | -10 .. 75 | -15 .. 80 | AAOS 0-80 |

Body cross-check dataset: CDC Normal Joint ROM Study (Soucie 2011), https://archive.cdc.gov/www_cdc_gov/ncbddd/jointrom/index.html .

Sources: AAOS normal ROM; Hume et al. 1990 (functional ROM); https://pmc.ncbi.nlm.nih.gov/articles/PMC4372184/table/tbl3 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC6436119 ; https://kenhub.com/en/library/anatomy/metacarpophalangeal-mcp-joints . Krishnan & Chipchase 1997 (passive MCP axial rotation). The coupled axial values are modelled (checked by `_tools/fp_hand_studio/tests/finger_hinge_check.py`: fist convergence ratio about 0.86).

Also: no twist jump over 45 degrees between two frames, and a hand or forearm never inside the torso, breasts, hips or skirt.

## Joint distances, bone stretch, and skin warp (`_shared/JointROM/joint_rom.json` -> `distances`, enforced by FP Hand Studio 2.2.9+ and `_shared/AnatomyQA`)
- **Parent→child joint separation / dislocation:** posed `|child.head - parent.head|` and `|child.head - parent.tail|` must stay within `max(2.0 mm, 3.0%)` of rest pose (`4%` on major runtime limbs in `AnatomyQA`).
- **Bone length & scale:** posed bone length `|tail - head|` within `2.5%` of rest; bone scale within `1.0 ± 0.02`.
- **Adjacent knuckle spacing:** adjacent finger MCP distances (`index↔middle`, `middle↔ring`, `ring↔pinky`) and `hand↔MCP` distances within `max(2.0 mm, 3.0%)` of rest pose.
- **Skin warp (edge stretch):** deformed hand/wrist skin edges must stay `<= 1.9×` rest length (catches candy-wrapper wrist twists and unweighted spikes).
- **Wrist twist with twist bones:** the `60°` forearm-roll cap applies only when the skinned mesh actually carries `lowerarm_twist_*` weights; otherwise enforce the `35°` bare-wrist cap.

## Retargeting checklist (the SkimmingForTheSpring throw broke on each of these, 29 Nov)
1. **Match the rest poses first.** If the source rests in a T-pose and the target in an A-pose, swing the target's arm rest bones onto the source's rest directions before copying rotations. Without this, every arm angle lands about 45 degrees low and goes through the body.
2. **Clamp every frame** to the table above (swing-twist split about the bone axis). Log how many frames each bone was clamped, plus every twist jump.
3. **Never "fix" a clipping hand by rotating the arm about the vertical axis or by large free rotations.** Small swing corrections only, capped at 30 degrees total, then clamp again.
4. **Judge from three views**: front, side, and the play camera's view. A view where the throwing arm is hidden proves nothing.
5. **Send the full-size frames to the `anatomy-reviewer` agent** before saying it is fixed. An arm hidden behind the body counts as "cannot be judged", not as a pass.

Code: `SkimmingForTheSpring/Tools/naiad_m2m_retarget.py` (`LIMITS`, `clamp_joint`, the rest-pose alignment `ARM_CHAIN`).

## Body volume and roundness (person, 18 Dec: "so shoulders wont get squished, volume of legs")
The skin is cut into rings across each limb bone, at 35%, 50% and 65% of its length. Every range-of-motion pose of `anatomy_gate.py model` (human bodies) must keep:
- **Thickness:** each mid-limb ring keeps **at least 70%** of its rest area.
- **Roundness:** each ring keeps **at least 70%** of its rest flatness (narrowest width divided by widest width).

A ring that falls lower is a squashed limb. It usually means armpit or hip skin weighted to the limb bone, or a missing corrective. Calibration on 18 Dec: good bodies keep 75–99%; the SodiumSwell diver kept 58% and 65% with the arms down, with visibly pinched upper arms (gallery 92).

**Rest sizes (notes only for now).** The largest mid-ring perimeter divided by height, as seen on good bodies:

| Part | Range |
|---|---|
| upper arm | 0.21–0.26 |
| forearm | 0.15–0.20 |
| thigh | 0.28–0.41 |
| calf | 0.21–0.29 |
| shoulder joints apart | 0.21–0.24 |

These are measured over clothes. They become limits once the accepted games' heroes have been measured. Rings at the ends of a limb (armpit, crotch, joint folds) and the torso are not judged yet: those cuts are not reliable.

Tool: `_tools/anatomy_gate/volume_check.py`. It runs inside `model`, writes `Docs/anatomy/model/volume.json`, and calls a limb that fails "squashed".

**See it in a held pose (person, 21 Dec: "very good way"):** use the `human-anatomy` skill, ring check (`/ring-check <model> [clip]`, any rig, arms and legs, finds the worst frame). Older single-pose version: `_tools/anatomy_gate/ring_wire_check.py` cuts the same rings in any posed clip frame and renders the body as wireframe with the rings drawn on it (green/orange/red), plus the view down each upper arm. Run it on every pose that lifts an arm above the shoulder or folds a limb hard (hands behind head, overhead reach, carry, sit). A red ring away from a joint point is a squashed limb: fix the pose, then the weights, then a corrective shape key driven in game (PriceOnYourHead `make_arrest_corrective.py`). Pair it with `_tools/anatomy_gate/bones_overlay.py` when a shoulder looks "dislocated": measure the shoulder joint's lift in the chest's frame (spine_03), because a world-axis clavicle lift on a leaning chest falls short.
**Shoulder blade too (person, 23 Dec: "you should also check the shoulder blade no only the arms"):** `ring_wire_check.py` also prints a `BLADE` line per side. The shoulder joint must rise (arm raise - 30) / 5 degrees in the chest's own frame, and at most 6% of the skin over the blade may be crushed. More than 7 degrees short reads as a dislocated shoulder.

## How much squish is allowed, per body part (person, 25 Dec: "research how much squish is allowed on any part of body")
Flesh moves, it does not vanish. Measured on real people:
- **Thigh and calf muscle:** girth shows no significant change from straight to 90 degrees of knee bend. **Knee:** +6.4% ([50 men, 3D scans](https://research.polyu.edu.hk/en/publications/analysis-of-knee-bending-motion-through-three-dimensional-scannin/)).
- **Waist:** +8% sitting, **hips** +7% (Choi and Ashdown 2011, quoted in [this thesis](https://conservancy.umn.edu/server/api/core/bitstreams/a84dd5d9-e28d-43b4-892a-dc56df93d6d7/content), p. 17).
- **Chest:** a full breath adds about 4 to 7 cm ([review and study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6410441)); the ribs do not get narrower when an arm moves.
- **Flexed upper arm:** roughly 5 to 10% more girth (calculator sites, weak source).

So in real life nothing gets much smaller; parts mostly get bigger. No study was found for how far a skin ring may shrink inside a fold. The game limits below are therefore **our judgement**: they allow for simple bone skinning, and the fold limit follows the 55% collapse limit already in `joint_check.py`.

| Part | OK (green) | Look (orange) | Squashed (red) |
|---|---|---|---|
| Middle of upper arm, forearm, thigh, calf | keeps 90%+ | 80-90% | under 80% |
| Beside the armpit, elbow, knee, hip | 80%+ | 70-80% | under 70% |
| In the crease of elbow or knee, groin | 65%+ | 55-65% | under 55% |
| Chest (rib cage) | 90%+ | 80-90% | under 80% |
| Stomach and waist | 85%+ | 75-85% | under 75% |

Numbers are kept area, and kept width in the worst squeezed direction; the lower one counts. The ring follows the skin it was drawn on, so folds can be measured. Hip rings include thigh skin and fold with the leg: judge a red one from the picture. The older 70% rule above stays for `volume_check.py` and `ring_check.py`.
Tool: `python .claude/skills/human-anatomy/ring-check/scripts/body_rings.py <model>` (16 hard poses and every clip in the file); limits in `squish_limits.json` beside it.

## Thick, short legs fold less (person, 26 Dec: "they are different races ... if so short maybe not same value range of motion and intensitity for crouch")
135 to 140 is the knee of a slim person. On a thick calf and thigh the two muscles meet much earlier; forcing the slim person's angle pushes the calf 8 to 12 cm into the thigh and its clothes, which looks like a bulge or a torn cloth edge.
**Measure it per body:** bend the knee alone in 10 degree steps and measure how deep the calf sinks into the thigh. The limit is the bend where that is about as deep as on the slim body the clip came from (5 to 6 cm at human size). RollForRealms, our judgement from that measurement:

| Body | Knee bend at most |
|---|---|
| Human, elf | 130 to 135 |
| Demon | 126 to 128 |
| Orc woman, goblins | 120 to 124 |
| Dwarf woman | 110 |
| Dwarf man, orc man | 106 |

**Apply it by a softer crouch, not by a stiff knee:** slow the bend over the last 28 degrees; planted feet stay where they are and the hips stay higher; a foot in the air moves away from the hip. Code: `_side/RollForRealms/Tools/races_v3/knee_room.py`. The same holds for elbows on very thick arms and for the hip under a big belly.

## ROM v2 additions (19 Dec, pending with body_status)
All numbers live in `_shared/JointROM/joint_rom.json` ("segments", "couplings"); `body_rom.coupled()` and `joint_check.py` (v2 only) enforce the ones marked gate:true.
- **Per-bone caps:** one spine bone <= 40, one neck bone <= 50, toes (ball/toe) <= 75 dorsi / 40 plantar, eyes <= 35 (25 up), jaw <= 30. Pelvis limits are data only (lying/seated clips turn it legitimately).
- **Gated couplings:** hamstrings (hip flex <= 80 with knee < 20), rectus femoris (hip ext <= 15 with knee > 90), knee twist 2 + 38 x flex/90, hip rotation seated IR 45 / ER 50 above 60 flex, hip abduction 60 in flexion, arm across chest 75 in front, ankle dorsi <= 20 with knee straight, arm raised sideways > 100 must not be turned in, shoulder rhythm (existing), joint speed <= 1000 deg/s (2500 in throw/punch/kick clips), no foot/toe/knee/hand joint > 3 cm below the floor, wrist never inside the head, ankle never through the other shin.
- **Arm couplings (gated):** hand behind the back (shoulder ext > 30) turned out <= 20; long reach (shoulder flex >= 100, elbow < 20) needs the collarbone forward >= 5. FP Hand Studio: elbow straight + fingers closed -> wrist ext <= 60.
- **Data only:** wrist flexion opens the grip (tenodesis, for hand tools), spine side-bend carries some twist (style).

## Humanoit MIT additions (21 Dec — hands, toes, broad-body clearance)
MIT-licensed math adapted from `azakhary/humanoit` (`src/extremities/angles.js`, `src/extremities/controls.js`, `src/body/parameters.js`; no Epic/DNA assets). Stored in `_shared/JointROM/joint_rom.json` under `toes`, `digit_couplings`, and `soft_tissue_clearance` (all existing AAOS/CDC clinical limits unchanged):
- **Individual toes (`toes`):** big toe MTP `[-32..63]°` / IP `[-20..60]°`; lesser toes MTP `[-23..63]°` / IP `[-20..43/43/42/37]°` / DIP active max `[34, 34, 34, 26]°`; splay fan `[-9, -4, 0, 5, 11]°`; axial roll `±12°`; lift/curl flexion budgets and anti-crossing chain ratios (`1.23` lateral / `1.30` medial).
- **Hand & grip coupling (`digit_couplings`):** palmar cup metacarpal `[0, 1, 6, 11]°`; progressive fist closure MCP `[45, 45, 43, 42]°`, PIP `[62, 57, 53, 57]°`, DIP `[40, 44, 42, 41]°` + close bonus (`+16°` PIP/DIP); cascade spread convergence `[11, 3, -5, -15]°`; thumb opposition arc (`CMC roll -24° / spread +19° / base +14°`); precision pinch preset; neighboring-ray splay push (`phalanx_lengths_mm: [88, 96, 92, 70]`, `slack: 1.85`).
- **Broad-body clearance (`soft_tissue_clearance`):** continuous arm abduction `room` (`0.068–0.625 rad`) and thigh separation formulas from normalized build offsets (`fullness`, `muscle`, `upper_arms`, `chest`, `shoulders`, `thighs`, `hips`).
