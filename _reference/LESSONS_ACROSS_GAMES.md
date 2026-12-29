# Lessons across games (BarrowSun, FeatherDaedalusKept, SocksAndSuspects)

Read this with `SocksAndSuspects_retro/KICKOFF_CHECKLIST.md` before any new game. Each line is a check that can fail.
Sources are the person's prompts in `<Game>/_prompts/` and the moderator's feedback.

## Asked for again and again (do these before the person has to ask)
- Main menu with start, sound and quit; pause, loss, win and restart all work in the first playable build.
- At most one speech card on screen at once, never over another card or the shrine/perk UI. Speech never stops the player from moving.
- UI the same size and style as the reference image. Too-big UI was rejected twice.
- Nothing passes through walls: the hero, followers, enemies, birds, thrown things. Nothing floats in the air (blocks, pots, ropes).
- No platforms or props placed across windows or doorways; trees never cross distant mountains.
- The game is not too easy. A player can't skip a level by bunny-hopping, and must take the key item before leaving the first room.
- Loot and side rooms are worth visiting; every glowing or special object has a purpose the player can see.
- Kanban columns side by side, never stacked.

## Arms, hands and first-person animation (BarrowSun)
- Left hand "warped weirdly": check each first-person hand from the play camera **and** from the side at full size, after every arm, scale or attach change.
- The first-person arm hangs off the camera at a measured scale (0.5 in BarrowSun). At that scale, 5 cm of arm movement shifts a held object about 280 px on screen. Size sway in pixels on screen, not in cm.
- Fingertips rendered black: a material slot or lighting-channel mismatch on the arm mesh. Check every material slot of the hands at full size in daylight and in the dark.
- Held objects (disc, lantern) sit in the hand's grip from a named bone or socket and never clip the fingers. Check with a close-up from the side.
- A glowing held object lit only on one side read as "a weird half glow". Its key light points from the viewer towards its face, not along one axis.
- "Movement animations can be improved": the arms need idle breathing, walk sway tied to the step phase, a sprint pose, a landing dip, a sway that lags behind fast looks and a slight lean when strafing. Arms that are frozen while walking get flagged.
- Camera shake only at big story beats (taking the sun), never constant.
- A thrown or fired thing leaves from the hand, never from the chest or the camera.

## Sound
- A "static" or "tzzz" noise in the background = a loop made of filtered noise (lantern hiss, sun hum). Before submitting, list every loop playing at the end of the run with its volume. Remove any noise-based loop, or low-pass it under 1 kHz and keep it under 0.2 volume.
- **The real BarrowSun static:** a looping asset (`S_SunBeam`, `S_GhostWhisper`) played as a fire-and-forget one-shot (`PlaySound2D` / `SpawnSoundAtLocation`). It never stops, stacks with every bolt, survives death and belongs to no actor, so deleting every Outliner object doesn't silence it. Check: no `Play2D`/`PlayAt` name may match the importer's loop list, and the audio helper cuts any looping asset played as a one-shot after one play.
- When the person says a sound fault is still there, search for every loop playing at that moment, not only the first suspect.

## Lights
- Lights that "turn off or on as you get close": never switch a light's shadow on or off by distance, and set `r.MinScreenRadiusForLights=0` so small lights are not culled by screen size.

## Outdoor endings
- An ending outside on a flat brown plain with a grey sky was rejected as "plain". Dress it from the start: green ground material, trees with leaves, shrubs, grass, rocks, a blue sky, hills to the horizon.
- After importing vegetation, look at one frame before anything else. Black foliage means a material that **failed to compile** (search the game log for `Failed to compile Material`). A mismatch between a texture parameter's default texture and its sampler type (Masks vs Color) breaks the whole master material.
- Mesh material slots set from Python do not stick unless the mesh is saved afterwards. Re-read the slots in a fresh editor run and confirm no `WorldGridMaterial` is left.
- Instanced static meshes added to an actor use `AddInstance(T, false)` (local space) when the transform is local.

## Effects and bodies (DrownedVigil)
- A material on an instanced static mesh needs `used_with_instanced_static_meshes`, or the game draws the grey default with no log error. Per-instance custom data also broke the material: use PerInstanceRandom plus MID parameters.
- Tune emissive FX to the scene's exposure. In a dark interior, values over about 3 bleach orange to tan or cream: check the colour in a real frame, never the editor preview.
- Place a lying corpse by sweeping its whole span, far foot to head, from the clip's last frame. A fall backward slides the legs behind the start point, and an origin-to-head sweep put legs through plinths.

- SpawnActorDeferred returns an actor even when FinishSpawningActor's collision test then destroys it: check IsValid/IsActorBeingDestroyed after finishing, and retry a failed boss spawn every frame (a one-shot spawn left DrownedVigil's Saint wave empty, a soft-lock).
- A new barrier round an objective needs three things the same day: it carves the dynamic navmesh (SetCanEverAffectNavigation, off when a piece breaks), the autoplay never picks an item inside it, and thrown items steer their rebound clear of it.

## Process
- Don't build while the person's editor has the game open: the link step fails with LNK1104. Ask them to close it first.
- Every material or asset fix is checked with a real game frame **and** a log search; a clean log alone has hidden a failed material three times.
- `_tools/ue_games_checks/`: film/locomotion/grip QA checks from AKIL3333/UE-Games (no licence: internal QA only, never in a game ZIP or asset library). Use only when the person asks for QA, through heavy_lock.py. See its README.md.
- (PowderBelow, moderator 6 Dec) An item never moves on its own to or from the hands: a pick-up has the hero step in and bend until the grip point meets the item where it lies, and a load/plug has the hands carry it to within 10 cm of its target; any held-item flight over 15 cm while the hands stay still is a bug ("how does the ball fly into the hand").
- (PowderBelow, 6 Dec) Moving a first-person arm rig more than about 30 cm off its rest pose shows the open sleeve end: reach with the body (step, bend, look) and cap the arm slide at 26 cm.
- (PowderBelow, 7 Dec) A work spot where the player stands to use something (a gun muzzle, a bench, a valve) has at least 1.5 m of free floor between it and the nearest wall on the player's side; within one step of a wall the camera and the held item clip into the planking (the run-in gun's muzzle sat 1 m off the hull).
- (PowderBelow, 7 Dec) A station the player is snapped to (gunner at a breech, seat, wheel) is fixed to the deck, not to a part that moves (the recoiling slide carried the gunner 4 m across the deck and left him there on release).

## From submission_rules_pack (8 Dec)

- A first-time viewer names the suspect and the clue from one frame: one suspect per camera, never two look-alikes in a feed, and every pin shows one plain line of what was wrong ("timestamp jumped back: tape cut"); jargon tags (CLONE SPLICE, WRONG ZONE) got "confusing, not fun". (VerdictLive)
- Three rooms of one game must differ at a glance in camera angle, wall, sign and props; three cameras sharing one set and one angle read as "videos are weird". (VerdictLive)
- A rival AI that is only a number is not a race: show its cursor moving to the target before it scores, so the player can beat it. (VerdictLive)
- Mirror water at night/day: the moon or sun light's own SpecularScale draws a white sheet over the play area; A/B one frame with it at 0 before masking the material glint (SkimmingForTheSpring, 5 Dec).
- A screen-in-screen grade that keys strong colours and duotones the rest turns faces and hands grey next to vivid clothes ("characters look erased"): skin must keep its own hue on every in-game monitor. (VerdictLive)
- A name plate over a character is at most its text plus 12 px and sits above the head; a lock-on box drawn over the body reads as "UI covering characters". (VerdictLive)
- A shadow-casting light attached to a swinging first-person arm makes every shadow swim with the stride: attach it to the body and ease it toward the prop in body space. (Lanternwake)
- A prop placed by its centre height floats over pits and dips: seat it on the lowest ground under its whole footprint, tilt flat slabs to the slope, and give the collision the same rotation. (Lanternwake)
- A dissolve that starts at the top reads as "VFX from the head, then it drops": a body drawn into a vessel lifts away feet first, and the burst lands at the head. (Lanternwake)
- Any material instance still on a dirt or placeholder texture reads as orange plastic under a warm lamp: give every wood prop a real wood set and check one lit frame. (Lanternwake)
- A "faked footage" clue where a person pops into view reads as paranormal: a tape edit shows a visible tear and changes something an edit really could (time, a sign, the shirt). (VerdictLive)
- Text drawn into a canvas render target that is added onto an emissive screen gets no backing: translucent plates add nothing. Write plates opaque with alpha = see-through, multiply the picture by that alpha, and check one frame. (VerdictLive)
- An ending that cuts to a fixed monitor or camera instead of the convicted/defeated character's own shot reads as the wrong answer: the payoff shot follows the outcome, and the frozen timer and goal hide under it. (VerdictLive)
- Autoplay that "finishes the feed it is on" camps one view for 80% of the film: pick the next target on a different view first, so every part of the premise is shown. (VerdictLive)
