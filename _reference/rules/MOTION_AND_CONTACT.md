# Motion and contact: no gliding, personal space, knockdowns (person's rule, 18 Dec)
Applies to every character, enemy, animal and creature in every game, player and AI alike.
Evidence: ExampleGame 18 Dec (husks inside the first-person camera, `_reference/anatomy_gallery/97_*`), ExampleGame 17 Dec (reversed fall clip used as get-up, body through the ground), ExampleGame and ExampleGame reviewers ("gliding").

## 1. No gliding: a body moves only as fast as its clip's feet
Every clip that is not a walk/run cycle (stagger, hit react, attack, charged attack, wind-up, recovery, cast, interact) owns the body's movement while it plays.
- **Root motion first.** Use the clip's own root motion (`EnableRootMotion` / montage root motion), or drive the capsule at the speed the clip's feet actually travel, measured from the clip (foot travel per second while planted).
- **Stagger / hit react:** the body stops, or steps backwards with the clip's own steps. Knock-back beyond the clip's steps is a stumble clip with visible steps, never a slide.
- **Attack and charged attack:** the body stands still, or advances no faster than the clip's own steps (a lunge clip for a lunge). Input movement is cut or scaled to the clip speed for the whole clip, wind-up to settle.
- **Turning during these clips:** at most the clip's own turn, or 90°/s with a turn-in-place clip; never a spin on planted feet.
- **Blend out:** locomotion only resumes after the clip's settle frame, blended 0.15-0.3 s, so the feet never skate in the hand-over.
- **Check:** log `QA-VIOLATION glide <actor> <clip> <cm/s>` when the capsule moves faster than 20 cm/s more than the clip's measured foot speed while a non-locomotion clip plays, or any planted foot slides > 2 cm.

## 1b. Walk and run cycles: the legs match the ground (person's rule, 22 Dec)
Evidence: ExampleGame 22 Dec, enemies "running in place": the run's legs moved about four times faster than the enemy covered ground, because the clip speed written in the code was wrong. Two faults, one cause: legs too fast = running on the spot; legs too slow = gliding.
- **Measure, never guess:** each gait's own speed is how fast the planted foot sweeps back under the body at rate 1, in cm/s, read frame by frame in Blender on the final mesh at its in-game scale. Not the clip's name, its source page or the average over a flight phase. Write it beside the clip name in code with the date and how it was measured.
- **Play rate = real ground speed / the clip's own speed,** updated every frame from the body's actual velocity, not the wanted speed (a blocked enemy stops its legs).
- **Rate stays between 0.8 and 1.3.** Outside that, use another gait, change the move speed or refit the stride in Blender. Never let a clamp hide it: a rate sitting on its clamp means the feet no longer match the ground.
- **Gaits meet:** each change-over speed (walk to jog to run) lies inside both clips' allowed range, with 0.15 to 0.3 s blends in step, and a small gap between the up and down speeds so it never flips back and forth.
- **The pace looks right for the body:** size, weight, load and mood fit the steps per second. A heavy enemy takes slow, long steps; short legs take quicker ones. Correct feet with a silly tempo still fail.
- **Face the way it travels,** or use a strafe or backward clip; a forward run never slides sideways.
- **Measure again** after any change to the clip, stride, rig, character scale or move speed. The old number is then wrong.
- **Check:** at each speed the game uses, log ground speed, clip speed, rate and planted-foot slide. `QA-VIOLATION foot-pace <actor> <clip> <rate>` when the rate is on its clamp or outside 0.8 to 1.3 for more than 0.3 s, or a planted foot slides over 2 cm. Then a 12-frame side strip with a fixed camera and a mark on the ground: the planted foot stays on its mark, and the body passes over it.

## 2. Personal space in fights
- **Anything that reaches past the capsule** (long weapon, stretched arm, jump, lunge, dash, roll): `WEAPON_CLIPPING.md` and the shared `ReachGuard`.
- **Stop distance:** an enemy stops at (its radius + the target's radius + 10 cm) or at the range its attack really reaches, whichever is larger. It never keeps pushing once in range: it plants, attacks or circles.
- **Bodies block.** Every character capsule blocks every other character (Pawn vs Pawn = Block); no overlap-only enemies. Crowds use avoidance (RVO or detour crowd) so they never stack into one spot.
- **Attack clips stay outside the target.** No limb or weapon enters the target's capsule except the hit frame's contact, and then by at most 5 cm. Check each attack clip from the side at the stop distance.
- **First person:** no enemy part comes inside the camera's near plane + 30 cm. Enemies stop further out (radius + 60 cm), and the player's hands and weapon retract, tip up or lower when an enemy body is inside their sweep, exactly as `FPHoldGuard` does for walls (extend the guard's trace to Pawns). Log `QA-VIOLATION fp-crowd <actor>` when an enemy mesh enters the near-plane box.
- **Third person:** the camera never goes inside an enemy; occlusion fade on enemies is not allowed, the camera moves instead.

## 3. Knockdown and get-up
- **Get-up is its own clip** (push up from back or front, knees under, stand). Never the knockdown played in reverse: reversed falls show the body sucked up by its chest and feet sliding back.
- **Matching side:** a fall onto the back uses a back get-up, a fall onto the front uses a front get-up. Pick by the pelvis facing at the end of the fall.
- **Space check before the fall:** sweep the falling body's path (capsule laid along the fall direction, the clip's full length plus 20 cm). If a wall, railing, prop or drop is in the way, do not play the fall: play a hit-against-the-wall reaction (back or side slams the obstacle, slides down or recoils) or a short stumble, aligned to the obstacle's surface.
- **On the ground:** every bone stays above the floor (traced per bone), the body rests on its back or front with limbs on the ground, and the shadow touches the body.
- **Check:** log `QA-VIOLATION fall-blocked` when a fall plays into geometry and `QA-VIOLATION reverse-getup` when a clip plays at a negative rate.

## 4. No damage goes unnoticed
Every damage event, to the player or to any enemy, routes through one function (`ApplyHitFeedback(Victim, Amount, HitPoint, Dir)`) that fires the cues below in the frame the damage lands. A hit with no feedback is a bug.
- **Player hit:** red-edge vignette pulse 0.25-0.4 s scaled by damage (green first-aid glow only for healing; never a red cross), a hit sound plus a grunt or breath, a camera kick of 0.5-1.5° away from the hit direction that eases back in 0.15 s (no blurring shake), the HP bar easing down with a "-N" pop, a direction marker for hits from off screen, and a flinch or stagger clip for heavy hits (stagger follows rule 1: no gliding). Controller rumble when a pad is in use.
- **Enemy hit:** hit-react or stagger clip by hit direction, a 0.08-0.12 s material hit flash (emissive or colour lift), an impact effect and sound at the contact point fitting the material, a "-N" near it where the style allows, and a bigger reaction on a kill (death clip, debris, sound). Optional 40-60 ms hit pause on the attacker's clip only, never the world clock.
- **Readable for the viewer:** each cue is visible at 1080p after compression; at least two different cues for every hit.
- **Check:** the game logs `QA-VIOLATION silent-hit <victim>` when damage is applied without passing through ApplyHitFeedback, and one 12-frame strip shows a player hit and an enemy hit.

## 4b. A miss never looks or sounds like a hit (person's rule, 23 Dec)
The other half of section 4. For anything that can hit or miss: melee, shots, thrown objects, spells, bites, grabs, vehicles, traps and hazards, by the player or against them.
- **Contact decides, never the button, the clip or a timer.** The attack sweeps its real shape (blade, fist, projectile, blast) from last frame's place to this frame's, only during its active frames. Hit effects start from that sweep's result, at its contact point. No contact means none of them.
- **One result per attack and target, decided once,** and every cue reads it:

| Result | Shows | Never shows |
|---|---|---|
| Hit | all the cues of section 4, at the contact point | |
| Blocked or parried | its own spark, sound and recoil where the weapon meets the guard | wound effect, hurt sound, HP loss |
| Dodged, protected (dodge or after-hit safety) or out of reach | the swing's own trail and whoosh, follow-through, recovery | impact effect, impact sound, hit flash, hit pause, camera kick, vignette, rumble, "-N", flinch, hit marker, combo or score |
| Hits the world | the surface's own effect, sound and mark, where it touched | flesh or armour effect, damage cues |

- **A dodge or safe moment is checked before any cue fires,** not only before the damage is taken off. A dodge may have its own cue (a whoosh, a "Dodged" word where the style allows), clearly different from a hit.
- **What you see and what counts agree:** no hit when the picture shows a clear gap, no miss when it shows the weapon going through the body. If an attack passes through a protected body on screen, fix the dodge's path or the reach so it visibly clears.
- **Nothing hits after the fact:** an attack that is interrupted, or whose target died or moved away, fires no late impact. A shot that reaches nothing flies on and ends out of sight or at its range, with no burst in empty air, unless the object itself explodes there (a timed bomb, a firework).
- **Areas count per target:** a blast shows its burst once, and hit cues only on those it reaches with a clear line.
- **Code:** impact effects, sounds and shakes are never placed on an animation notify or a timer. Notifies may only start the swing's trail and whoosh and open or close the active frames.
- **Check:** log `QA-VIOLATION false-hit <attack> <target>` when any hit cue fires without a contact result in the same frame, or on a dodged or protected target. Strips of each attack: a hit, a dodge at the last moment, a swing at empty air, a step just out of reach, a block if the game has one, and the attacker interrupted.

## 5. Blends and repeats (person, 18 Dec)
- **Every change is planned, not only every clip.** List the from-to pairs in the move list (walk to attack, attack to hit, pick-up to run, paired move to walk). Each blends 0.15 to 0.3 s through the AnimCrossfade player, feet planted and held grips kept, and interruptions halfway through have a defined result.
- **Paired moves** (loading, opening, stealing, takedowns, hand-overs): both sides planned from the contact point and played on one clock (`paired-move` skill), eased in to the start mark and blended out, with no jump in body or camera.
- **Same both ways, so no flip (person's rule, 23 Dec):** when an item, handle or target looks the same turned round (plank, rod, crate, barrel, two-handled chest), whichever way it already lies is correct. Pick the nearest matching way round and the nearest side once, at the start, and keep it through carry and set-down; never turn the item, wrist or body 180° to reach an "official" rotation. Turn it only when the difference shows: a front, top, label, blade, spout or keyed end. How: `paired-move` skill, "Same both ways: never flip". Log `QA-VIOLATION needless-flip <item> <degrees>` when a symmetric item turns more than half its symmetry step.
- **Repeated sounds:** common one-shots have 3 to 5 versions, never the same one twice running, pitch varied by about 5%, and a limit on how many play at once, so a burst never stacks into one loud noise.
- **Repeated hits:** a new hit never restarts the stagger from frame 0. Rotate 2 to 3 reactions, play small hits on a staggered body as a light additive shake, and give a short protected moment after a heavy hit, so nobody is locked in a stagger. The hit still gets its cues (section 4). Screen flashes merge rather than strobe.
- **Repeated looting:** each pick-up finishes or flows into the next; counters add up in one place and messages never pile up.
- **Check:** loot 5 things quickly, take 5 hits quickly, press attack 10 times quickly, hit 3 enemies at once. Look at 12-frame strips of the joins, and listen to the sound of each burst.

## 5b. Fast taps never push a held item into anything (person's rule, 27 Dec)
"if i spam WWWWW ADD movement there is not enough time for blend to retract spear" (ExampleGame: the spear went up to 91 cm into a fountain and 60 cm into a ramp).
**Cause:** each tap restarts the arm blend half way, so the item hangs between two holds; the wall check looked only ahead of the hand, never at the back end; the lift was an ease that lost the race.
Every third-person game with a long held item (spear, rifle, staff, two-hander, tool):
- **One steady hold while tapping.** A second change of the move keys within 0.4 s, or something solid within the item's reach (where he looks or wants to go), keeps one upright carry for 0.5 s more. Only the legs change clips.
- **The last word is geometry, never a blend.** After the pose, trace from the fist to both ends of the item. Slide it inside the clear span at once, ease only within that span. If sliding is not enough, turn it upright along the wall (at most about 17 degrees a frame).
- **Start early, let go late:** look 0.1 s ahead along the movement, and keep the lifted hold 0.35 s after the wall is gone, or each tap drops it again. Test the kept lean every frame as well: after a quick turn it can point into the next thing, and then it is dropped at once.
- **Trace the drawn triangles**, the same as the detector does, and try leaning back when a ledge is over the hand.
- **Detection:** in test runs trace both halves of the drawn item every frame against the drawn triangles. More than 2 cm inside for 3 frames logs `QA-VIOLATION pike-clip` (name it after the item). Any one fails the run.
- **The test:** real key events, taps of 3 to 9 frames mixed with holds of 16 to 30, in W, A, S and D; at a wall, up, down and across a ramp, and on guard at a wall. Holding W alone never shows this fault.
Working code: `ExampleGame/Source/ExampleGame/Private/SPHFighter.cpp` (`WatchKeys`, `PlaceWeapon`, `ShaftInside`, `WatchShaft`), test scenes G to K in `SPHMoveTest.cpp`. First person: `_shared/FPHoldGuard`.

## 6. Every clip knows the room it needs (person's rule, 23 Dec)
Evidence: the person keeps seeing kicks that carry the body into a wall instead of bouncing off it, and bodies that fall backwards into walls and floors. One cause: the capsule guards only the root, while the clip moves the body away from it. This is planned when a clip is ADDED (M4), not found at the end.
- **Measure first.** Before a clip is wired, run `_tools/clip_room.py` on it (through `heavy_lock.py`, with the game's capsule radius and the character's scale; add a held weapon's length yourself). It prints how far the body reaches forward, back, left, right and up, and how far the pelvis drifts from the capsule. Save the table as `Docs/v1/clip_room.md`. Grades: FITS (inside the capsule), REACH (a normal stride or arm swing just past it: gate CL-9's reach probe covers it), SWEEP (all the rules below).
- **The capsule travels with the body.** A clip whose pelvis drifts more than 10 cm (kick-off, lunge, leap, dodge, knockback, fall) moves the capsule: root motion, or a swept move along the clip's own path. The mesh never leaves its capsule and snaps back.
- **Sweep before and during.** Every clip marked SWEEP sweeps a body-sized shape along its measured path before it starts, against walls, props, railings, slopes, ceilings, drops and other bodies, and again each frame while it moves.
- **Each SWEEP clip has a planned answer when the way is blocked,** written in the same table:

| Move | Blocked by a wall or prop | Over a drop or slope |
|---|---|---|
| Kick-off, leap, dodge | bounces: feet or hands meet the surface, a short push-off or stumble clip, sound and dust | a real fall, or the move is refused with a visible reason |
| Attack, lunge | stops at the surface with its impact effect, then a recoil clip | the lunge stops at the edge |
| Knockback, stagger | back or side hits the wall, wall-hit clip, slides down | trips over the edge into a fall |
| Death, knockdown | turns the fall to a free side; no free side: slump down the wall | the body follows the slope or steps, or falls the full way |

- **Falls pick a free side.** Trace the lying body's full length (the table's Back or Forward reach plus 20 cm) behind, in front and to both sides, then play the fall that fits. After the fall the body matches the ground under head, pelvis and feet: no limb inside it, none hovering over it. `_shared/LooseItems` watches every dying body for this (`QA-VIOLATION corpse-*`) and drops what it held.
- **Fix the position, not only the pose.** Moving the body to a clear spot is swept and eased over 0.15 to 0.3 s, never a jump. Never hide the fault by turning collision off, shrinking the capsule or fading the body.
- **Watch it in play.** The game sweeps a small sphere (6 to 8 cm) between the last and current place of the head, chest, pelvis, hands, knees and feet against solid world geometry, and logs `QA-VIOLATION body-wall <actor> <clip> <bone> <cm>` over 1 cm. Skip only intended contact (planted feet, hands on a grip or ledge), named in the table.
- **Check, when the clip is added:** play each SWEEP clip facing a wall, with its back to a wall, in a corner, beside a waist-high prop, on stairs or a slope, at an edge and beside another body, 20 cm away and at half its reach. Side strips of 12 frames, plus 0 `body-wall` lines. A clip not tested this way is not wired into gameplay.
- **Test again** when the clip, its speed, the character's size, the capsule or the level's walls change.

## Proof for a handover
- The four burst checks in section 5, and a strip of each from-to change the game uses.
- 12-frame strips at 30 fps, from the side and the play camera, of: a stagger, each attack, one charged attack, an enemy reaching the player, a knockdown in the open, a knockdown against a wall, and the get-up.
- Section 4b's strips: hit, late dodge, empty air, just out of reach, blocked, interrupted. The log shows 0 `false-hit`.
- A play-log search shows 0 `glide`, `foot-pace`, `body-wall`, `fp-crowd`, `fall-blocked`, `reverse-getup`, `corpse-*` and `loose-*` lines.
