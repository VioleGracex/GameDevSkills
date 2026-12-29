# Movement and locomotion: common issues (player and enemies)

Guidance, not a gate. Harvested 17 Dec 2026 from every game's `Docs/coordination/tasks.json` (the 6 games in this folder, the 29 games in `_library/Reuse/`, and `G:/Finished_Unreal_Projects`), every `_prompts/` and `Review/` folder, the moderator text the person pasted, `V1_FAULT_STATS.md`, `LESSONS_DETAIL.md`, `ANATOMY_MISTAKES.md` and `ANIMATION_PLAYBOOK.md`. About 330 movement cards across 36 games.
Values are listed here only where a card proved them. For tuned numbers, see `MOVEMENT_BEST_VALUES.md` (kept by another session).

Short game names: SSW SodiumSwell, POYH PriceOnYourHead, FR FalseRelief, PC PolarCapstan, TDL TwinDepthLance, DS Deadstep, FMM FatesMiddleManager, LATB LongbowAtTheBreach, FOTA FrostOnTheAllotment, PPP PipsPineconePicnic, PP PegasusParking, PTC PatchTheColossus, CC ChalklineClimb, SAS SocksAndSuspects, SFTS SkimmingForTheSpring, VL VerdictLive, BS BarrowSun, WD WyrmDerby, LW Lanternwake, SC SedanCharge, TIHM TideInHerMirror, F44 FangsInFourFour, BC BalloonCorps, TL Trenchline, CoT ChoirOfTeeth. UNF, EDI and RP are the early games named in `ANATOMY_MISTAKES.md`.

---

## Part A: player character (ordered by how many games it appeared in)

### A1. Feet glide, skate or moonwalk (play rate not tied to ground speed): 13+ games
- **How it looks:** the legs cycle while the body slides over the ground. Too slow a rate reads as a moonwalk or ice skating, too fast as "legs jiggling" or scurrying. The planted foot visibly slips.
- **Where and words:** `ANATOMY_MISTAKES` row 13 calls it "the single most repeated fault" (UNF, EDI, RP, 5+ rounds), row 62 (FOTA, LATB, SAS). FR moderator: "shaky camera, running movement" (run was sliding). POYH person: "moon walk, player movement feel". SSW reviewer: "the walking animation can be better"; person 17 Dec: "running looks like moon walk low gravity slow movement". VL: "courier gliding". PTC: "giant glides: step size too small, steps in place". PPP: "walk too fast/rapid". Also FMM F-38, PP PP-35, TIHM T-49, F44, CoT.
- **Root cause:** `MaxWalkSpeed` was chosen for game feel, then the clip was played at speed / stride. The rate landed far from 1 (POYH 0.8, SSW 0.9, PPP 2.6x). Or the stride was a guessed number, or the rate was clamped (PPP had a 0.45 rate floor that slid). The clip's own root drift was left in (VL). Mesh2Motion strafe clips play mirrored in UE (LESSONS_DETAIL: 7 cm/frame slide).
- **Fix that worked:**
  - Measure each clip's stride in Blender (planted foot to the same foot planted again, cm per cycle at rate 1). Store it with the clip (SSW `FSSWLocoClip::Stride`, `SSWDiverAnim.h:23`; FMM `FMGait.h`; DS `Docs/strides.json`).
  - Set `MaxWalkSpeed` to the clip's own ground speed so it plays near rate 1: POYH jog 310 → 385 cm/s, SSW jog 425 cm/s (`SSWDiver.cpp:15`), FR run 7.1 m/s stride match.
  - Drive phase from distance moved, not time (`Phase += Dt * Speed / Stride`, `SSWDiverAnim.cpp:122`). Pick walk or run from real ground speed (LATB T-82 `Locomote()`).
  - Remove root drift from the clip (VL T-18).
  - When no clip fits the wanted speed, change the clip, not the rate. SSW N-7 measured 7 candidate clips first.
- **Cheap early detection:** log `rate = speed / stride` for each locomotion state. Treat a rate outside 0.85 to 1.15 at the top speed of a state as a fault. Use AnatomyQA `foot-slide` (more than 2 cm per contact) and LATB's `LB-GLIDE` (moving with no walk clip playing). Before wiring a clip, put a table of each clip's measured speed next to the speeds in code.

### A2. Turning is jittery, snaps or flutters the legs: 10 games
- **How it looks:** the body turns in one frame, wobbles back and forth, or over-shoots. The legs flutter or cancel their stride mid-turn. Characters spin in place.
- **Where and words:** SSW person 17 Dec: "when walking rotating it IS BUGGGGGYYYY… jittery rotation into smooth". CC moderator 6 Dec: "the character's movements … feels shaky at a lot of instances throughout the game" (turn rate 720 was part of it). POYH FB2-02, FMM P-14 ("one-frame rotation snap"), PPP G-98, FR M6-6, FOTA R2-MOVE ("no jerky starts, stops and turns"), SFTS H-38 (finale turn 240°/s with a hard start and stop: "the naiad's movement is a little jittery"), SAS (lock-on camera "keeps changing direction of my movement").
- **Root cause:**
  - The turn rate was too high (600 to 760°/s) with no easing.
  - `bOrientRotationToMovement` fought a separate yaw set in code.
  - SSW N-42: during a turn, the move direction relative to facing swung to the side or back, so the directional blend mixed back and strafe clips into the forward stride. The strides cancelled and the legs fluttered.
  - A turn started or stopped at full rate in one frame.
- **Fix that worked:**
  - One owner of yaw. SSW sets `bOrientRotationToMovement=false` and turns in Tick with one damped turn: rate eases in and out, at most 495°/s light and 315°/s loaded, with no overshoot.
  - Clamp the move direction to within 25° of facing while turning, so side and back clips stay out of the mix.
  - Turn rates that settled: 330 to 480°/s (CC 720 → 480, PPP 600 → 420, FMM 600 → 420, SSW 400 → 330). FR uses 760 with a high acceleration, for a fast game.
  - Scripted turns (endings, interactions) use one eased turn of about 1.3 s, and the action starts only after it ends (SFTS H-38).
- **Cheap early detection:** use AnatomyQA `turn-snap`. Take a 12-frame strip of a 180° turn made with real keys (W, then S). It should be even, about 7 to 16° per frame at 30 fps (SSW N-46). Log the per-frame yaw delta and flag sign flips.

### A3. "Shaky" movement overall (camera and body jolts): 8 games
- **How it looks:** the whole picture judders on steps, slopes, landings, rides and hits. The reviewer cannot tell whether the cause is the body or the camera.
- **Where and words:** CC moderator: "fix the character's movements as it feels shaky", "refine the characters movements and the game will be approved". PC moderator: "gameplay is very shaky and stuttering", "camera movement can be more steady and smooth". FR: "shaky camera". FOTA person: "movements seem a bit jerky". LW L-137/L-142 "jitter and glitch". PTC person: "golem movement janky/shaking in place". BS moderator: "movement animations can be improved a bit".
- **Root cause:**
  - The camera pivot followed the capsule's step-up pops with no smoothing (CC, LW, PC).
  - Shakes were too strong (FR).
  - Shake and HUD ran on real time instead of the game clock (PC M2).
  - Tick order was wrong: the rider ticked before the moving drawer (CC C-59).
  - Eye height used a threshold, so it judders on slopes (LW).
  - PTC: stop-motion pose stepping was left on.
  - Push-apart code shoved bodies every frame (FMM F-77).
- **Fix that worked:**
  - Ease the camera pivot's Z over step-ups and landings (CC C-108, LW L-137).
  - Use a spring on eye height (LW L-142).
  - Cut shake to 25 to 30% and lower tilt, for example 5 → 1.2° (FR F5, PC F36).
  - Put shake and HUD on the game clock (PC M2).
  - Add a tick prerequisite so a rider ticks after its base (CC C-59).
  - Replace per-frame shoves with an eased drift of 80 cm/s (FMM F-77).
- **Cheap early detection:** take 30 frames of walking up a stair and over a ledge with a fixed follow camera. Diff the camera Z per frame, and treat any step over 2 cm in one frame as a fault. The `pan_flicker.py`-style 30-frame pan also catches body judder.

### A4. Abrupt speed changes and jiggly or fluttering starts and stops: 7 games
- **How it looks:** the hero lurches to full speed, slams to a stop, or the legs whirl for a few frames on a start ("legs move so fast jiggling"). Small stiff shuffle steps appear after an action.
- **Where and words:** FOTA moderator: "Between (00:45-00:48) Granny's movement speed increases abruptly. Refine acceleration, deceleration, and animation blending". SSW person 17 Dec: "when i start moving the legs move so fast jiggling" (N-39), "movement so weird after using lever" (N-35). FR "softer start and stop", PPP G-98, F44 F-52, FOTA R9-5, `ANATOMY_MISTAKES` row 52 (legs snap between a run stride and a stance).
- **Root cause:**
  - The short walk stride was played at a high rate on the way to jog speed, because the jog took over too late (110 cm/s).
  - Acceleration was too low, so the walk band lasted too long.
  - A foot-lock settle fought the walk after an action (SSW N-35).
  - Blending between stance and locomotion was missing.
- **Fix that worked:**
  - SSW N-39: jog takes over from 70 cm/s, the blend follows speed 60% faster, and `MaxAcceleration` 760 → 1150, so a start goes straight into long jog strides.
  - FOTA R2-MOVE: the idle/walk blend follows speed, the stride rate stays steady, and the walk starts on a contact pose.
  - Braking set so the hero stops in about 0.25 s (SSW `BrakingDecelerationWalking` 1700).
  - Blend stance and locomotion over 0.25 to 0.35 s (AnimCrossfade).
- **Cheap early detection:** take a 12-frame strip of "stand still → full speed" and "full speed → stop" with real keys. Plot speed and leg rate per frame. A leg rate above 1.3x or a jump of more than 0.3x between frames is a fault.

### A5. Slow motion, floaty or low gravity: 6 games
- **How it looks:** the run reads as wading or as moon gravity. The body bobs high with a long airborne phase and a slow cadence. Actions play in slow motion.
- **Where and words:** SSW person: "running looks like moon walk low gravity slow movement" (N-51, open), "why is he jittery gliding and slow motion when making lever pull" (N-41). POYH: jog played at rate 0.8, "slow motion". FR person: "movement feels slow/heavy". FR M6-3: jog bounced 23 cm, air pose stiff. PTC, the opposite: "RUNNING INSTEAD OF WALKING SLOWLY" for a heavy giant.
- **Root cause:**
  - The clip played below rate 1 to fit a lower speed.
  - The chosen clip is a light jog with a long flight phase and low cadence, so even at rate 1 it floats.
  - The vertical bob was too big.
  - Gravity was 1.0 with no extra fall gravity.
  - Lever walk-in crawled at 0.14 to 0.28 of walk speed for the last metre, and the turn settled slowly (SSW).
- **Fix that worked:**
  - Raise the speed to the clip's own speed, or pick a clip with a higher cadence. Never slow the rate.
  - Cut the bob with leg IK (FR M6-3: 23 → 9 cm).
  - Raise fall gravity, and use variable jump height with coyote time (FR J1). SSW `GravityScale` is 1.5.
  - Faster rates and acceleration (FR M6-6: accel 3000, brake 2700, turn 760).
  - Interactions approach at normal pace, then make one eased 0.2 to 0.32 s glide and turn onto the mark (SSW N-41).
- **Cheap early detection:** compute each clip's cadence (steps per second) and flight height when it is measured. Compare it with real people: a normal walk is about 1.8 to 2 steps/s, a jog about 2.6 to 2.9 steps/s. A slow-cadence clip at jog speed reads as moonwalk however the rate is set. Watch the run once at full size from the side, against a real-world run.

### A6. Interaction approach is a crawl, a detour or a snap: 7 games
- **How it looks:** the hero shuffles on the spot near a lever or chest, walks left and then in, teleports or rotates in one frame onto the mark, or steps into the object.
- **Where and words:** SSW: "interaction with lever moves weirdly! to left then to lever / to adjust it takes so long" (N-38), foot slides of 2 to 7 cm while turning in (N-30). FMM P-14: "characters teleporting to chests". POYH H-37: "boarding … no snap" (H-30: walked through the seat and sat down in one go). PPP G-156: "still walks into the bowl even when standing close"; G-69: guests snap into the seat. SAS FB2-G: lunge snap. FOTA F-10 and R-7: set-down spin.
- **Root cause:**
  - The approach target flipped between two marks every frame (SSW N-30).
  - The path went to a point behind the object first.
  - Use stepped the hero up to 110 cm forward to a grip spot (PPP).
  - Collision was turned off for a sit (POYH).
  - A seated loop popped in after the sit clip was skipped (PPP).
- **Fix that worked:**
  - Latch the target once chosen.
  - Walk a straight line to the mark: brisk while far, walk speed over the last 1.2 m, a slow step over the last 25 cm, then a quick final nudge (40 cm/s) and the turn. That makes about 2 s from 2.8 m (SSW N-38).
  - One eased glide and turn of 0.2 to 0.32 s while the action clip blends in over 0.25 s (N-41).
  - Paired move in the object's own frame (`paired-move` skill, POYH H-30).
  - Always play the sit clip on arrival, and fade the walk pose from where the body stood (PPP G-69).
- **Cheap early detection:** log the target id and distance per frame during an approach, and fail on any flip. Take a 24-frame strip of every interaction from the side.

### A7. Foot locking and IK make it worse: 3 games
- **How it looks:** small stiff steps after an action, feet stuck while the body moves, or IK snapping feet.
- **Where:** SSW N-31 added a foot lock (zero flags at the lever stop), then the person saw shuffling, and N-37 removed it ("i think we need remove feet locking"). DS (17 Dec) kept a lock capped at 5 cm and eased out on lift, which worked for walk start and stop slides of 3 to 4 cm. TIHM T-49: foot slides at walk starts after a turn.
- **Root cause:** the lock corrected more than a few cm, or ran during locomotion, so it fought the clip.
- **What worked:** a lock only on transitions, capped at 5 cm with two-bone IK, eased out when the foot lifts (DS `ApplyFootLock`). Slides over 5 cm are fixed in the clip or the state machine, never by IK. This is the CLAUDE.md "runtime corrects at most 5 cm or 10°" rule.
- **Cheap early detection:** take a 12-frame strip right after each action ends. Any extra step that is not in the clip is a fault.

### A8. Pose snaps between states (missing blends): 7 games
- **How it looks:** a one-frame jump from run to stance, from idle to action, or from fallen to carrying on restart.
- **Where:** `ANATOMY_MISTAKES` rows 52 and 64 (SC, DODS, PPP, WD, LATB, BS, SAS). LESSONS_DETAIL: raw `PlayAnimation` snaps (DODS). SC person: "they snap up to holding sedan animation that is so unprofessional".
- **Fix that worked:** every clip change goes through `_reference/AnimCrossfade/` (0.25 to 0.35 s). Debounce walk → idle by 0.25 s, and resume clip time on blend-back (LATB T-79). Restart reopens the level instead of resetting poses.
- **Cheap early detection:** AnatomyQA `limb-jump` (more than 25 cm in a frame) and `pose-pop`. Grep the code for `->PlayAnimation(` outside the cross-fade player.

### A9. Hero steps onto props or catches on stairs: 6 games
- **How it looks:** standing on top of valve housings, chests or bollards. Boots through stair steps. Stuck at the top of a stair.
- **Where:** SSW N-40 ("make sure i cnat get on top of stuff like that"), TL M2-1 (boots on a bollard rim), FMM F-115, PC F31 (caught on single steps), POYH H-111 moderator 17 Dec: "there is the clipping issue while walking on the stair", FOTA F-8 (shed bench).
- **Fix that worked:**
  - `MaxStepHeight` 30 → 18 (FMM).
  - `PerchRadiusThreshold` 24, and knee-high props not step-up-able (TL; `CanCharacterStepUpOn = ECB_No` on props).
  - A smooth invisible ramp over stairs, with the feet traced to the real steps (PC F31).
  - Pawn-only guard boxes over benches (FOTA).
- **Cheap early detection:** walk and jump into every prop type once, from the side. Log the base actor under the capsule, and flag any base that is not floor.

### A10. Stiff or unnatural walk (clip choice, arms, gait): 8 games
- **How it looks:** stiff arms, pinched shoulders, legs rubbing, arms locked by a carry pose, "hopping unnatural".
- **Where and words:** FOTA moderator: "Her walking animation looks unnatural, almost like her trousers are chafing … Fix her gait, leg spacing, hip movement, foot placement and animation blending". PPP moderator: "The squirrel remains stiff … Its hopping movement looks unnatural". POYH AUDIT-01 and H-19 ("formal walk was stiff"), PTC ("legs clip through body … move like walking golem not running golem"), CC C-44 (a carry pose locked both hands), BC B-17, FR J3 (stiff arms in the air). Fault stats: "walking looks awkward", "squirrel stiff".
- **Root cause:** a clip chosen by name, not watched; a clip made for another body type (`clip_search` BODY tag); a carry or idle layer overriding the arms; no gait research for creatures.
- **Fix that worked:**
  - Choose by watching candidates on the real mesh (POYH H-18/H-19: Mesh2Motion walk with natural arm swing, plus a Quaternius sprint).
  - For creatures, write a gait sheet first (PPP G-109).
  - Arms layered only where a pose needs them (CC C-44).
  - Body-type-matched clip sets (anatomy gate `clips`).
- **Cheap early detection:** front, side and back views of walk and run on the hero, at full size, before wiring. Run `anatomy_gate.py clips`.

### A11. Gliding while acting or being pushed: 4 games
- **How it looks:** the hero slides while throwing or striking, drifts while standing, or the feet float during an action.
- **Where and words:** PTC person: "when throwing i can move so it glides!", "when i stand in middle i keep gliding or something pushing me" (wind push). SFTS F-12 (feet float and glide during a throw). FMM F-101 (crowds glide when pushed).
- **Fix that worked:** stop to throw (planted throw) and remove the wind push (PTC D1). Plant the feet with two-bone IK while throwing, releasing when the foot lifts more than 6 cm (SFTS `PlantFeet`). Make crowd drift a real step via movement input with the walk clip (FMM F-101).
- **Cheap early detection:** any velocity over 5 cm/s while a non-locomotion clip is fully weighted is a fault (a log line).

---

## Part B: enemies and NPCs (ordered by frequency)

### B1. Turn in place by spinning the actor while idle plays (skate round): 6 games
- **How it looks:** a guard or bidder rotates on the spot with the feet still, or walks sideways.
- **Where and words:** POYH H-25, person: "Bidders/guards turn in place by gliding" (`POHBidder.cpp:346` spun at 190 to 330°/s). PP T122 and T233 ("glides round on idle"). LATB T-8, person: "Enemy walk: face travel direction, no sideways glide". VL T-25 ("courier walking sideways"). TIHM T-38. PPP G-58.
- **Fix that worked:** play a turn-in-place step clip, or the walk at a low rate, while turning more than about 30°. Turn first, then step. Speed drops while turning (LATB T-8, PP T122 with a 0.25 s blend; the step finishes before blending out). Guards turn at about 200°/s and act only once within 12° (POYH H-65).
- **Cheap early detection:** log `yaw rate > 60°/s and speed < 20 cm/s and clip == idle` as `QA-VIOLATION turn-glide`.

### B2. Walking in place or gliding in a frozen pose (wrong state): 6 games
- **How it looks:** legs cycle with no ground covered, a raider slides in a raised-sword pose, or the dead keep walking.
- **Where and words:** LATB T-80 (the `SetWalking(false)` left `bSprinting` on, so the legs froze in guard), T-82 ("no walking in place"), T-73 (walk anim only when moving). SC T-91 (chargers loop their walk after the loss). Reuse prompt: "when died characters keep walking infinite". SC T-25, CoT N-13 (too slow).
- **Fix that worked:** one `Locomote()` picks walk or run from real ground speed, with leg rate = speed / clip stride (LATB T-82). Reset every state flag on a state change. End states stop every locomotion clip (SC T-91).
- **Cheap early detection:** `LB-GLIDE` style log: moving faster than 30 cm/s with no locomotion clip weighted, or a locomotion clip weighted at under 10 cm/s.

### B3. Bodies overlap, walk through the player or push-jitter: 9 games
- **How it looks:** an enemy runs into or through the hero, crowds shake, and the camera ends up inside a crawler.
- **Where and words:** FOTA moderator: "(01:40) Granny walks directly through the duck". PC F06: "Crawlers walk through the player and the camera goes inside them". POYH H-31: "guard runs into him (bodies overlap)". FMM F-77 (push jitter), F-101. VL T100: "people pass through each other". PPP G-28. SAS R3-H (64 cm gap). BS FB-45 (ghosts lunged through the thief).
- **Fix that worked:**
  - A personal-space radius, and the enemy stops in front (BS: lunge stops 150 cm in front; PC: stop, hit and push back).
  - Eased separation at 80 cm/s instead of a per-frame shove (FMM).
  - Walkers detour round others with 85 cm clearance (VL).
  - Hard body spacing of 1.2 m for staged pairs (LATB T-49).
- **Cheap early detection:** AnatomyQA `body-overlap`. Log the minimum distance between pawns against the sum of their radii plus 10 cm.

### B4. Orbiting, spinning or over-turning near a target and on paths: 4 games
- **How it looks:** a character circles a chest or the leader, zigzags on a navmesh, or flips side to side when dead ahead.
- **Where:** FMM F-44 (orbiting chests), PP T121 ("Horse spins in a circle"), PP-31 ("horses rotate a lot on navmesh"), PC M2.
- **Root cause:** the turn circle was bigger than the distance to the goal; obstacles past the goal bent the path; path points near the character's own feet were used as steering targets.
- **Fix that worked:** skip trail points under 1.6 m, and turn on the spot at 150°/s when the target is beside or behind (PP T121). Fade steering over the last 1.6 m, stop if there is no progress for 0.5 s, and use a turn rate of 600 → 420 (FMM F-44). Smooth heading with a lookahead (PP-31).
- **Cheap early detection:** log the sum of heading change over 3 s with less than 50 cm of progress. More than 270° is an orbit.

### B5. Stuck, never arriving, or path and collision disagreeing: 5 games
- **Where:** BS FB-88 (a skeleton chased for 40 s without ever arriving), LATB T-73 and T-87, PP PP-19 (walk grid missed fences), BC B-16, FMM F-91.
- **Fix that worked:** replan after 1 s blocked (LATB T-73). After 8 s with no progress, put the enemy back on the nearest walkable floor (BS). Make the navmesh step height and radius match the capsule (LATB T-87: step 45, sweep radius 42). Carve barricades into the navmesh.
- **Cheap early detection:** log distance to goal every second, and fail on 3 s without progress.

### B6. Enemy pace or rotation wrong for its kind: 4 games
- **How it looks:** drones are frantic, heavy giants run, skeletons crawl.
- **Where and words:** POYH H-113, person 17 Dec: "the drones move franticlly slow down how they move and scan and rotation speed" (open). PTC: "move like walking golem not running golem … HEAVY feeling" (R-3: foot-driven walk at about 100 cm/s, cadence capped at 0.85). CoT N-13 (skeleton walk 30 → 40 cm/s).
- **Fix that worked:** set speed and turn rate from the creature's real reference. Heavy things move their body by the planted-foot sweep, with thud, dust and shake (PTC R-3).
- **Cheap early detection:** write each enemy's speed, turn rate and cadence in the README next to a real-world reference.

### B7. NPCs move while the player can't (cutscene or intro): 1 game, high severity
- **Where:** SAS PT-07 (the ferret acted during the intro while the duck was locked). **Fix:** a `MayMove()` gate shared by every AI tick.

---

## Part C: first 10 minutes on a new game's locomotion

1. **Measure before wiring.** For every locomotion clip, record its stride (cm per cycle), its ground speed at rate 1, its cadence (steps/s) and its flight height, in `Docs/strides.json`.
2. **Speeds come from clips.** Set each state's `MaxWalkSpeed` to its clip's own speed, so every state plays at 0.9 to 1.15 rate at its top speed. If the feel needs another speed, pick another clip.
3. **Phase from distance.** Advance the cycle by `Speed / Stride`. Choose walk or run from real ground speed, never from the wanted state.
4. **One owner of yaw.** Either orient-to-movement or your own damped turn, never both. Start at 330 to 480°/s with eased start and end, and keep the move direction within 25° of facing while turning.
5. **Starts and stops.** Acceleration high enough that the walk band passes in about 0.1 to 0.4 s. Braking stops in about 0.25 s. Hand over to the jog early (about 70 cm/s). Every state change goes through the cross-fade player.
6. **Step-up rules.** `MaxStepHeight` at most about 30 (18 where props are knee high), `PerchRadiusThreshold` set, `CanCharacterStepUpOn = No` on props, and a ramp collider over stairs.
7. **Camera smoothing.** Ease the pivot's Z on step-ups and landings, keep shake at 30% or less, and run everything on the game clock.
8. **Enemies.** Use a turn-in-place clip, or turn then step. Use the same speed-to-stride rule. Keep a personal space radius and use eased separation. Replan when there is no progress. Stop every locomotion clip on end states.
9. **Logs on day 1.** AnatomyQA (`foot-slide`, `turn-snap`, `limb-jump`, `body-overlap`), plus `turn-glide` and `LB-GLIDE`-style "moving with no locomotion clip" lines for every character.
10. **One look in motion.** With real keys, take 12-frame strips at 30 fps of each of these: a start from standstill, a stop, a 180° turn, a walk into an interaction, and one enemy turning and approaching. Watch them at full size from the side and the front. Stills never prove movement.

---

## Part D: SodiumSwell against this list (17 Dec, from `_prompts/` up to P-1217-175750 and the cards up to N-51)

| Pattern | Status in SodiumSwell |
|---|---|
| **A5 Slow motion / floaty / low gravity** | **Open, the main complaint now.** N-51, person 17:57: "running looks like moon walk low gravity slow movement". The jog plays at rate 1 at 425 cm/s (`SSWDiver.cpp:15`), so the rate is no longer the cause. The likely cause is the clip itself: N-7 chose the M2M jog (426 cm/s), a light jog. Next step: measure its cadence and flight height against a real jog (about 2.6 to 2.9 steps/s), and if it is slow or floaty, swap to a higher-cadence run or raise speed with a faster clip. Also check that bob is not exaggerated and that `GravityScale` 1.5 is used while running (it only affects jumps). |
| **A1 Glide / moonwalk (rate vs speed)** | Mostly fixed (N-4 → N-7: rate 1, phase from distance in `SSWDiverAnim.cpp:122`). Re-check after any N-51 clip swap: the stride must be re-measured for the new clip. |
| **A2 Jittery turning** | Fixed in N-42: one damped turn, at most 495°/s, move direction within 25° of facing. N-46 checked it with real keys: 180° in about 0.45 s, peak 12 to 16°/frame. Gamepad stick path not verified. |
| **A4 Jiggly start** | Fixed in N-39: jog from 70 cm/s, accel 1150. The person also asked to "bring back the older run" (N-39 kept the clips unchanged), so it is worth re-asking when N-51 is done. |
| **A6 Interaction approach (lever)** | Fixed through N-30, N-38 and N-41: target latched, straight approach, eased 0.2 to 0.32 s snap with a 0.25 s blend. The person had asked for exactly "a little smooth snap". |
| **A7 Foot lock fights** | Yes, seen and reverted: N-31 added a lock, N-35 and N-37 removed it. If foot slide returns at stops, use the DS-style 5 cm-capped transition lock, never a full settle step. |
| **A9 Steps onto props** | Fixed in N-40 (valve housings). |
| **A10 / clothing in motion** | Open, related: N-50, the back suspenders are cut off when running; N-43 and N-44 belt and suspender rounds 1 and 2 of 3. Not locomotion itself, but it shows in every run frame. |
| **Body vs world while interacting** | Open: N-47, backpack and shoulder clip through the lever handles (doing). |
| **B-patterns (enemies)** | SodiumSwell has no walking enemies in the latest cards (the boom hit M-6 is fixed: fall-forward reaction, turn capped at 35°). Nothing open. |

**SodiumSwell short answer:** open now are A5 (moonwalk, low gravity, slow run: N-51) and the clothing seen in the run (N-50), plus the lever body clip (N-47). A1, A2, A4, A6, A7 and A9 all appeared there during 14 to 17 Dec and are closed by cards with values.
