# Camera and scene changes: never a snap (every game; person's rule, 16 Dec)

The person keeps seeing the view jump, and it has ruined recordings. Every change of view, whether between shots, between scenes, from play to a cut-scene or onto a target, is **eased or dipped**, never a one-frame jump. That covers:
- moving from one camera to another;
- turning onto a target;
- pulling in or out;
- going from play to a cut-scene and back.

Animation pops are the same fault on a body: every clip change goes through `_reference/AnimCrossfade/`.

## What went wrong (21 Nov to 16 Dec)
| Where | What the person saw | Cause | What fixed it |
|---|---|---|---|
| IndigoTorcRun intro | "FIX INTRO TRANSITION CAMERA FROM GATE TO GUARD IT IS SNAPPY" | A hard cut from a wide gate shot to a close shot glued to the walking guard, which also jerked every time he turned | A dip to dark of 0.3 s at each shot change; each shot pushes in slowly over its 2.8 s; the follow shot trails the guard with lag (5a66333) |
| BalloonCorps intro | "the camera intro snaps so fast as soon as i start game", "camera movement is still fast" | The title-to-play move was too short and too fast | A slower tour with eased start and end |
| TerracottaTail | "cinematic transation sucks" (16 Dec) | Hard cuts between intro shots | In progress in that lane |
| PowderBelow (moderator) | "the camera moment ... feels lil jerky" | Follow speed and rotation not damped | Smoothing on the follow |
| SixChargesOfPowder (cannon) | "camera jumps so weirdly when i let go i see myself further than expected" | Dismount set the camera straight to the walking boom | Ease from the mounted view back to the boom |
| AuditorBelow | "camera snaps to first gear always", "glitching on pillars" | Interaction focus snapped to a fixed target; collision pull-in jumped | Eased focus; pull in fast but release slowly |
| CombatMegaPack | "when i space bar roll near wall ... camera weirdly snaps upward so fast" | Roll look-ahead put the probe inside the wall | Short look-ahead that stops at walls; rise slowly |
| RetentionPolicy | "if free look dont snap to boss or rotate player it is FREE CAMERA" | Free look was auto-recentred on the boss | Free camera stays where the player put it |
| SpringbladeGauntlet | "rooms map are so tight camera might move weirdly" | Tight rooms pull the boom in and out | Pull-in and release limits below |
| DeadboltMotel, IndigoTorcRun (bodies) | Wings "snapping", hounds "snaps to another animation then back", character "snap left side" | Clips switched with no blend | AnimCrossfade on every switch (same rule, on bodies) |

## The rules
1. **Shot change inside a cut-scene, intro or title.** The default is a **soft cut**: dip to dark (or to the game's paper or ink colour) over 0.12–0.18 s, change the shot while dark, then fade in over 0.18–0.25 s. That is about 0.3–0.4 s in all.
   - A **camera blend** (`SetViewTargetWithBlend(..., BlendTime 0.6–1.2, VTBlend_EaseInOut, exp 2)`) is allowed only when a sphere sweep (radius 12 cm) along the whole blend path, sampled every 10 cm, hits nothing. It must never blend through walls.
   - A **hard one-frame cut** is allowed only on a beat that hides it: a flash, an impact or a hard sound hit.
2. **Play to cut-scene and back, title to play, win or loss to end card.** Use a blend from wherever the camera is now (ease in and out, 0.6–1.2 s), or a dip to dark.
   - The HUD is already hidden when the change starts (Hidden UI rule).
   - Control returns only after the camera has settled.
   - "Try again" goes through a fade and never shows a title frame.
3. **Every shot moves a little.** A held intro or cut-scene shot drifts or pushes in slowly (2–5 % of the field of view, or 20–60 cm over the shot). A frozen still reads as a slideshow.
4. **Follow cameras trail, they are never glued.**
   - **Position:** frame-rate-independent damping (`FMath::VInterpTo`, or the spring arm's `CameraLag` 8–14 with `CameraLagMaxDistance`).
   - **Rotation:** `CameraRotationLag` 8–12, or `RInterpTo` at most 360°/s.
   - A subject turning a corner must not swing the shot in one frame.
5. **Targets are reached, never snapped to.** Lock-on, interaction focus (gear, lever, cannon), mount and dismount, ledge and climb views all ease to the new framing.
   - Use a critically damped spring, time constant 0.15–0.3 s.
   - Rotation turns at most 540°/s.
   - On release, ease back to the normal boom from where the camera is now, never from the boom's rest place.
6. **The player's free camera is theirs.** Never recentre it, never snap it to a boss or target, and never turn the player's body with it, unless the player pressed lock-on.
7. **Collision moves are fast in, slow out.**
   - **In:** the boom shortens at once on a hit, so the camera never goes into the wall.
   - **Out:** it lengthens back over 0.3–0.5 s (spring arm probe plus interp).
   - **Tight rooms:** clamp the boom to the room so it doesn't pump in and out every step. Use a minimum length and hysteresis of about 15 cm before it lengthens again.
   - **Look-ahead** (rolls, dashes, aiming) stops at walls and never sends the probe through them.
8. **No shake without a cause,** and any shake decays smoothly. A screen shake belongs to a visible impact (CLAUDE.md "Every action reads and lands") and fades out over ≥ 0.2 s.

## The check that can fail (add it to the game's QA tick)
Each frame, compare the view with the last frame:
- location jump > 40 cm, or rotation > 20°, at 60 fps;
- field-of-view change > 3°.

If the jump falls outside a declared cut (a code flag set for the dark frames of a soft cut, or a hidden hard cut), log `QA-VIOLATION camera-snap <from> <to> <cm> <deg>`.

The check runs in every normal play and intro run. One hit fails the run.

## How to prove it
- For each transition (title to play, every intro shot change, play to cut-scene, mount and dismount, lock-on, death, win and loss to end card), take a 12-frame strip at 60 fps across the change. Check it shows:
  - a dip, or a smooth move;
  - no frame where the view jumps;
  - no HUD flash.
- Then one look in the person's build. Recordings from the person are the final judge.
