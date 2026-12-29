---
name: paired-move
description: "Two bodies or a body and an object moving together: hand over, open, pull, sit, grab, takedown, dock. Also for shaky or drifting interactions."
---

# Paired move: plan the interaction once from the target, then play it on one clock

## Core principle
When several moving parts must meet (body, view, hands, held item, target), **fix one shared plan in one shared reference frame before anything moves**. Do not let each part keep correcting toward targets that the other parts keep moving.
The target is the anchor. Everything else is a known path relative to it, driven by one timer.
This is how games do takedowns, finishers, door opens and vaults: two actors play one animation lined up to an anchor point.

## Why the problem happens
A frame-by-frame interaction usually recomputes each part's goal from the current state of the others:
- the body steps toward a point near the target;
- the lean or crouch is worked out from the current distance;
- the view eases toward the item;
- the item aims at a spot measured from the hands or the body.

Each of these is a feedback loop, and they feed each other. When the body moves, the lean goal changes. That changes the hand position, which changes the item goal, which changes where the view eases to. Add collision (the body sliding along the target's shape) and you get:
- jitter and back-and-forth in the camera;
- a body that scrapes, stalls or slides sideways near the target;
- items that drift, overshoot or go the wrong way. A goal defined "in front of" something can lie toward the viewer and below the frame.
- fixes that never converge: every tweak to one loop disturbs another.

**Recognise it by:** the problem gets worse near the target; tuning one rate or offset fixes one stance and breaks another; logs show goals changing during the move.

## Method
1. **List every part that will move** during the interaction: root or body, view or camera, crouch or lean, each hand, the held item, and the target if it animates.
2. **Pick the anchor:** a measured point and direction on the target (a muzzle face and bore direction, a hinge and handle, an enemy's root and facing, a socket's opening and axis). Read them from the target itself, never from typed world offsets.
3. **Plan once, at the moment of commitment** (the click or button press), all in the anchor's frame:
   - **Item path:** the fixed waypoints the item must pass. Usually line up in front of the opening, touch the face, then go inside or to its seat. Make the item turn to its final orientation before it enters, by the shortest turn that looks the same (see "Same both ways: never flip").
   - **Actor stand pose:** where the eye or body must be for the action to read well and stay within reach. Choose it relative to the first waypoint: a set distance back, a set height above, on the side the actor already favours (it gives the shorter walk).
   - **Validate the pose once:** a single overlap or room test at the end pose. If it is blocked, try fallbacks in order: step further back, then the other side. If nothing fits, cancel to a simpler fallback and log it. Never solve it per frame.
   - **Derived values:** the crouch or dip (standing height minus planned eye height, capped), the view (look at the first waypoint with a small offset so the action sits slightly below centre), and a reach check (hand target at most about 90% of arm length, so elbows stay bent).
   - **Log the plan in one line** (side, distances, walk length, crouch, turn), so problems can be read from the log.
4. **Play it on one clock**, in phases. Every moving value is a function of time only:

   | Phase | Share of the move | What happens |
   |---|---|---|
   | Approach | ~40% | Body and view ease from the start pose to the planned pose together. The item stays in the carry grip. |
   | Present | ~20% | Change grip, for example the second hand lets go. The item moves to the first waypoint and lines up. |
   | Act | ~20% | The item follows the waypoints. The hand stays on it. |
   | Recover | ~20% | The hand withdraws, the body rises, control comes back. |

   Use smoothstep (or a similar ease-in, ease-out curve) for every interpolation. Ease the body, view and crouch on the *same* curve so they move as one.
5. **Remove every per-frame correction** during the move: no collision-swept stepping (the end pose was already validated), no recomputed lean, no view easing toward moving goals, and no camera collision against the target itself.
6. **Hold player input** for the move's duration, which is short (about 1 to 1.5 s). Keep pause and cancel available.
7. **Hand off cleanly at the end:** apply the result (state change, sound, score), reset the item and give control back, all on the same frame.

```
on_commit(target, item):
    A = target.anchor()                        # point + direction, read from the target
    path = [A.p + A.dir*(item.radius+gap), A.p + A.dir*touch, A.p - A.dir*depth]
    pose = first_free([stand_spot(path[0], side, back) for side, back in fallbacks])
    if not pose: return fallback_interaction()
    plan = Plan(start=actor.pose(), end=pose, view=look_at(path[0]) + pitch_offset,
                crouch=clamp(stand_eye - pose.eye_z, 0, max_crouch), path=path)
    log(plan); lock_input(); t = 0

on_tick(dt):
    t += dt; e = ease(t / approach_time)
    actor.set_pose(lerp(plan.start, plan.end, e))     # no sweep: end pose already validated
    view.set(lerp(plan.start.view, plan.view, e))
    item/hands follow plan.path by phase(t)
    if t >= total: apply_result(); unlock_input()
```

## Rules
- **Plan once per commitment, never mid-move.** Replanning brings back the chase. If the target can move, store the plan in its local frame and convert to world space each frame. The plan follows the target; it does not change.
- **Ease all body parts on the same curve.** Separate rates make parts arrive at different times, which reads as wobble.
- **Make the approach long enough to read calm:** about 0.5 s for a step plus a 30–50° turn. In testing, 0.4 s gave about 7° of turn per frame at 30 fps and looked hurried.
- **Define item waypoints on the target's axis,** not "in front of the actor". Points defined from the actor drift as the actor moves.
- **Validate the end pose, not the path, for short moves** (under about 60 cm). For longer moves, also test one midpoint.
- **Keep reach at 90% of the limb or less:** fully straight arms look broken, and IK stretches.

## Same both ways: never flip
If an item, handle or target looks and works the same turned round, every matching way round is already correct. Never turn it, the wrist or the body 180° to reach one "official" rotation.
1. **Write each item's symmetry down once,** next to its grip data:

   | Looks the same when turned | Examples | Allowed ways round |
   |---|---|---|
   | end for end | plank, rod, bar, plain crate, stretcher, two-handled chest | 2 |
   | by quarter turns | square box, tile, cube | 4 (cube: 24) |
   | by any angle round its axis | barrel, bottle, log, pole, ball (every axis) | any roll |
   | never | sword, key, gun, bottle standing up, crate with a front or a label | 1 |

2. **At commitment, choose the nearest:** build the target rotation times each allowed turn, measure the angle from the item's rotation now, take the smallest. Do the same for the hands (either end, either handle, left or right hand) and for the side the actor stands on: take the shortest walk and the smallest wrist turn.
3. **Then keep it.** The choice is made once, stored in the plan and never picked again mid-move. The item stays that way when it is held, carried, handed over and set down; it is not straightened to the official rotation on attach or at the end.
4. **Interpolate the short way** (if the dot product of the two quaternions is negative, negate one), so an equal rotation never spins the long way round.
5. **Turn it only for a reason the viewer can see:** a real front, top, label, blade, spout or keyed end, a different weight at one end, or liquid inside. Then the turn is a deliberate, eased part of the move.

```
best = min(symmetry_turns, key=lambda s: angle_between(item.rot, target.rot * s))
plan.item_rot = target.rot * best          # stored once, used to the end
```
An item that turns more than half its symmetry step (over 90° for end-for-end, over 45° for quarter turns, any roll for a round one) took the wrong choice.

## Validation
- Start each interaction with the item both ways round and from both sides: the item, wrists and body take the short way each time, and nothing spins.
- Log the view's largest per-frame step and turn during the move. A smooth curve has one peak, which is fine. Any back-and-forth, or a spike well above the curve's peak, means something is still correcting per frame.
- Watch frame strips covering the whole move from every starting side (left, centre, right) and with every item type. The item must visibly reach the target, and nothing may pass through the target's surface.
- Run the same input from the same start twice: the result must be identical. Plan-driven motion is deterministic.
- Warning signs: a stand pose that is often blocked (the anchor offsets are wrong for this target's size), or a reach check that warns (bring the stand pose closer or allow more crouch).

## Worked example: loading a ship's cannon in a first-person game (one implementation)
- **Problem:** the player carried a powder bag or ball to the muzzle and clicked. Every frame, the code swept the body toward the muzzle and recomputed lean, crouch and view toward the moving item. Near the barrel the capsule slid along its collision and the view shook. The item's "in front of the mouth" goal lay toward the camera and down, so it drifted out of view. About ten rounds of tuning rates and offsets each fixed one stance and broke another.
- **What worked:**
  - Anchor: the muzzle face and the bore axis.
  - Waypoints: one item radius plus 6 cm in front of the mouth, then 2 cm out (on the face), then 14 cm inside.
  - Eye spot: 38 cm back from the first waypoint, along a blend of the bore axis and the player's side (about 0.75 and 0.65), and 40 cm above it. Crouch capped at 45 cm.
  - One capsule overlap test, with fallbacks of 10 cm further back (four tries), then the other side.
  - Timeline: 0–0.5 s step and turn; 0.5–0.78 s the second hand lets go and the item is presented; 0.78–1.02 s the item goes in with the palm behind it; 1.02–1.32 s withdraw and rise. Player input is held for 1.3 s.
- **Evidence:** the camera's peak step and turn went from erratic shaking to one smooth peak (about 6 cm and 4–6° per frame). The item was seen entering the bore from all six tested stance and item combinations. The game's owner called it "amazing" after many failed rounds.
- The numbers above are tuned for a person and a cannon at human scale. Re-derive them for other targets, keeping the same structure.

## Transfer examples
- **Door open:** the anchor is the handle and the hinge axis. The hand path follows the handle's arc; the body stands at the arc's start, off the door's swing.
- **Hand-over between two characters:** the anchor is the receiver's hand socket. The giver's item path ends there. Both bodies' stand poses are planned together, and both reach on one clock: the receiver grips before the giver lets go.
- **Robot arm placing a part in a fixture:** the anchor is the fixture's datum and insertion axis. Approach above the axis, align, insert, retract, with no live re-targeting from a jittery sensor during insertion.
- **UI transition:** the anchor is the destination layout. Compute each element's start and end rects once, then tween them all on one curve. Letting each element chase the live layout causes jitter.

## Boundaries
- **Do not use it when the target moves unpredictably during the action** (a dodging enemy, a swinging rope). Plan short segments with explicit re-plan checkpoints between phases, or use a reactive controller.
- **Do not use it for long free movement:** navigation belongs to normal locomotion. Commit to a paired move only once the actor is near the target.
- **Do not use it when the player must keep steering mid-action** (precision aiming). Plan only the parts that need to line up.
- If a validated pose cannot be found, fall back to a simpler, less cinematic action rather than forcing the paired move through geometry.

## Full description (for search)
Use when a character, camera or tool must act on a specific object or another character (loading, inserting, opening, pulling, handing over, sitting, takedowns, docking, grabbing), or whenever an interaction looks shaky, jittery or drifts. Typical symptoms are a camera that wobbles near the target, a body scraping along collision, a held item drifting the wrong way, or every fix moving something else. Teaches planning the whole interaction once, in the target's own frame, then playing it on one clock.
