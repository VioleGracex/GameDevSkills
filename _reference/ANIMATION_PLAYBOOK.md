# Animation playbook: every new game, every character
Built from 4 projects that broke on animation (`animation_research/REPORT.md`). Each rule below stops a fault that cost hours there. Visual version: `animation_research/review.html`.

## Step 0: lock the base, before any clip (stops root causes 1 and 2)
- **Mesh grade check** on the hero, close up, at the play camera. Pass when:
  - knuckles, elbows, knees and shoulders have at least 3 edge loops;
  - weights blend across each joint, with no rigid PIP/DIP steps;
  - joint pivots sit at the joint centre.
  A crowd-grade mesh fails, so replace it. Never tune angles on it (TIHM T-15, 600 min).
- **Rig lock:**
  - rest pose matched to the clip source (T vs A, `JOINT_LIMITS.md` retarget list);
  - facing +X;
  - unit scale with scale keys stripped from every clip;
  - quaternions read sign-safe (`w >= 0`).
  Record it in the README as `RIG LOCKED <date>`. A locked rig is never swapped mid-game; swapping cost EDI 710 min.
- **Clip sanity on import:** check that no clip carries scale keys, that additive clips are flagged additive, and that the root faces the right way. The import script logs `ANIM-IMPORT <clip> scale=0 additive=<y/n> yaw=<deg>`.

## Step 1: source ladder (stops root cause 3)
Climb only when the rung below has no fit. Write the rung and the reason on the kanban card.

| Rung | Source | Gate question |
|---|---|---|
| 1 | Library: search the clip catalogue first (`_tools/clip_catalog/clip_search.py "<action> <species>"`, spec `_reference/CLIP_CATALOG_SPEC.md`): Mesh2Motion (342 clips, 9 rigs incl. horse, fox/dog/cat, bird, shark, dragon), Quaternius UAL1 + UAL2, UE template, our own asset libraries. Then Mesh2Motion remix (bridge 127.0.0.1:4173) | Does any clip match the action, speed and body type? Watch 3 candidates' previews. |
| 2 | New human: swap the character onto the clip skeleton before the rig lock (`SKELETON_SWAP.md`, in test), then play the clip as is. Rig already locked: retarget the best clip onto it | Do the clamp and collision logs stay clean? |
| 3 | Layer small fixes on top: fingers (FP Hand Studio), prop sockets, an additive lean | Is the fix under 10° or 5 cm per bone? |
| 4 | Hand-key in Blender or Cascadeur | Card pastes the `clip_search` "no fit" result and says why rungs 1–3 failed. Key poses from reference (contact, down, passing, up), never by script tables alone. |

- **Timebox:** a clip that fails 2 review rounds goes back down the ladder (another library clip, or a new base). It is never patched a third time.
- **Variety:** one clip set per weapon and per body type; men and women get their own locomotion. Each action has at least 2 variants when it repeats more than 3 times a minute.

## Step 2: body rules, on every clip
- **Clip body type matches the character (person's rule, 13 Dec).** Before choosing a clip, check it was made for this body: a woman's clip (narrow, crossing walk; arms close in; hip sway) on a man's broader body sends the elbows into the torso, crosses the knees and breaks joints, and a man's clip on a slim woman swings the arms wide of the body. Search with the body in the words (`clip_search.py "male walk"`, which marks each `BODY: female/male clip` and ranks the other kind down), use one clip set per body type, and never share a set between men and women. On a skeleton swap or retarget, the clip skeleton's proportions must match the character: `anatomy_gate.py clips` now fails a clip whose skeleton has other shoulder-to-hip proportions, an elbow, forearm or hand more than 30% deep into the torso or hips, or knees that cross. Fix by picking the clip set for this build or re-proportioning the skeleton, never by patching joints.
| Rule | Pass when | Why (source) |
|---|---|---|
| Range of motion | every bone inside `JOINT_LIMITS.md` swing/twist | RP P1 shoulder 180°, wrist 68° |
| Roll per frame | no twist jump > 45° between frames; wrist roll ≤ 60° incl. forearm | TIHM 360° "towel" wrists |
| Forearm twist (auto) | `_tools/twist_check.py --rest <skinned .fbx or rig .blend>` on every exported clip prints TWIST-OK (animation-only FBX need `--rest`, else TWIST-UNKNOWN): lowerarm ≤ 20° (45° with twist bones), upperarm ≤ 60°, wrist ≤ 35° (JOINT_LIMITS), jump ≤ 30°/frame | SFS bless elbow spiral (85° forearm roll) |
| No self-intersection | no limb capsule inside another body capsule unless the card asks for contact | RP hands through the back; EDI hand into body |
| Prop vs own body | held prop clear of the torso, head and both arms by ≥ 1 cm | CMP prop-body warnings; ANATOMY rows 39, 61, 78 |
| Reach | hand target ≤ 90% of arm length, elbows visibly bent | ANATOMY row 53 |
| Grip | every character's, on the real item: fingers closed to contact (FP Hand Studio `check_grip_contact` pass), nothing through the palm; body contacts on a sheet with both bodies (`grips.md`, AN-13) | EDI notebook through the palm |
| Balance | centre of mass over the support polygon in every held pose; outside it only mid-step or mid-fall | "poses that lose balance" |
| Feet | slide < 2 cm per contact; planted foot height ±1 cm of ground | RP Dodge_F, CMP dodge 2.3 cm/f |
| Room | `_tools/clip_room.py` run on the clip before it is wired; SWEEP clips have a blocked answer and pass the wall, corner, prop, stairs and edge test (MOTION_AND_CONTACT 6) | kicks and backward falls into walls (person, 23 Dec) |
| Weight and impact | wind-up, contact, follow-through and settle each visible (≥ 3 frames at 30 fps) | RP "katana stiff, not like combo" |
| Additive | additive clips only played as additive | RP J16 661 min |
| Blends | every switch through the cross-fade player (0.25–0.35 s) | RP hammer snaps |

## Step 3: runtime rule (stops root cause 4)
- C++ IK and overlays may correct **at most 5 cm or 10° per bone**. Log `QA-VIOLATION ik-overcorrect <bone> <cm/deg>` above that.
- A bigger correction means the clip is wrong: fix it in the clip (Step 1), not in code.
- No arms-only overlay on top of a full-body action unless both were authored together.

## Step 4: checks that gate (stops root cause 6)
Script checks, in Blender (Full Body Studio `check_clip`, or `motion_guard.py` until it exists) and at runtime (AnatomyQA):

| Check | Threshold | Tool | Log tag |
|---|---|---|---|
| bone range of motion | table | `measure_rom_violations` / AnatomyQA | `rom` |
| roll jump | 45°/frame | `motion_guard` | `roll-pop` |
| limb jump | 25 cm/frame | AnatomyQA | `limb-jump` |
| self-collision | capsule overlap > 0.5 cm | body capsules | `self-hit` |
| prop vs body | overlap > 1 cm | body capsules + prop box | `prop-body` |
| foot slide | 2 cm per contact | AnatomyQA | `foot-slide` |
| balance | CoM > 3 cm outside support for > 0.2 s while standing | `balance_overlay` | `balance` |
| grip miss | wrist-to-grip > 10 mm, digit sink > 1.5 mm | FP Hand Studio | `grip` |
| bone scale | any scale ≠ 1 | import script | `scale-key` |

**One warning = not verified.** A log row with warnings is never marked "Verified" (CMP marked 14-warning rows verified).

## Step 5: eyes (the checks never replace this)
Front, side and the play camera, plus a 12-frame 30 fps strip of each action. Send them to the `anatomy-reviewer` before calling anything done. A hidden limb counts as "cannot judge", not as a pass.

## Step 6: who does the work, how many rounds, and your named tools (stops the Pip and Mesh2Motion faults)
Evidence: PipsPineconePicnic's squirrel took 41 sheets. v1–v29 came in 3 h 8 min (one every ~6.5 min) from an Opus 5.5 session at low/medium effort. v20 and v29 look almost the same. Your note: "only making small fixes each time … GET PERFECTION IN ONE GO". You opened a new session at about v38. Separately, you named Mesh2Motion (PegasusParking horse legs, SkimmingForTheSpring throws) and work went on with hand-edited keys. Details in `animation_research/REPORT.md`.

### Model and effort per job (main session and every subagent)
| Job | Model | Effort |
|---|---|---|
| Hero or character mesh build or rebuild (turnaround match, sculpt, fur, paint) | Opus 5.5 | high (a rebuild too, never xhigh) |
| Rig, skin weights, retarget, clip fix scripts | Opus 5.5 (Sonnet 5.5 for simple props/trims) | high |
| Escalation after a failed 3rd round of the same asset | Opus 5.5 (never Fable 5.2: too expensive) | high, fresh session with a written brief |
| Fresh-eyes visual review (anatomy-reviewer, mismatch list vs reference) | Opus 5.5 | high |
| Library search: watch and rank Mesh2Motion / Quaternius candidates | Sonnet 5.5 | medium |
| Mechanical jobs: renders, contact sheets, copying, manifest, kanban | Sonnet 5.5 or Haiku 5.5 | low |

Never do 3D modelling or animation at low or medium effort. Pass `model` (and `effort`) explicitly on every Agent call for 3D work; never leave it to the default.

### Rounds, not tweaks
- **A round fixes every listed mismatch at once.** Before building, list all visible mismatches vs the reference, ordered: proportions → face → silhouette → colour/material → detail. One script run applies all of them, then one comparison sheet. A new version for a single tweak is not a round.
- **A fresh reviewer judges each round,** not the builder: an agent that only sees the sheet and the reference returns the top mismatches. That list is the next round's input.
- **3 rounds per asset per session.** The card shows `round N/3`. After round 3 fails: stop, write the brief (what is still wrong, measured numbers, files, what was tried), and either rebuild from the turnaround or start a fresh session on the escalation row above. Never a 4th round of patches in the same session.
- **Minimum gap:** a round includes a full-size side-by-side with the reference. A sheet every few minutes means the comparison was skipped.

### Your named tool is an order
- When you name a tool, source or asset ("use Mesh2Motion", "the M2M throw", "FP Hand Studio"), the current approach stops at once. No more key edits on the old clip.
- Switch in the same turn and write it on the card: `USER-NAMED: <tool> · switched <time>`.
- After a named library clip is in, key edits are limited to rung 3 (fingers, prop socket, ≤ 10° / 5 cm per bone).
- If the tool truly can't do it, show the proof (search terms tried, candidates watched, why each failed) and ask before going back. Never silently return to the old clip.

## Paired moves: getting two bodies onto their marks (21 Dec)
Arrests, takedowns, hand-overs, sit-downs, grabs. Never inch a character into place with small steps (stop, re-measure,
step, stop): it reads as a robot. Pros plan the mark once and hide the last correction inside motion. These are tools,
not musts: pick the cheapest one that removes the visible fault in **this** case, and say which you chose and why.
1. **Plan the stop point once, arrive moving.** Compute the mark from the other body's position and facing (its own
   frame) when the move triggers; aim the whole approach at it, slow into it, start the action on the last step.
   No re-aim after the approach starts. Often this alone fixes it.
2. **Motion warping** (UE `MotionWarping` plugin, `UMotionWarpingComponent` + warp targets set in C++): a warp window
   on the approach / wind-up stretches and turns the root so the clip ends on the mark. Worth it when clips have root
   motion and the error varies run to run; overkill for one fixed scripted spot.
3. **Contextual Animation** (UE plugin): both characters' marks derived from each other, both walk in, clip warps the
   rest. Worth it for several paired moves or two animated participants; heavy for a single one-off.
4. **Correction budget:** leftover error is eased out over 0.2-0.4 s while a body part is already moving, at most
   ~5-10 cm and 10-15 deg, feet kept planted (stride/distance matching or foot IK). More error = the plan was wrong:
   re-plan, never shuffle.
5. **Snap only out of sight:** a camera cut, a fade, or a frame hidden by a big fast action. Never in plain view.
Check: 12 frames at 30 fps from the play camera across the arrival; no forward-back foot motion, no turn on the spot,
no slide over 2 cm. See also the `paired-move` skill (`_reference/PAIRED_MOVE.md`).
