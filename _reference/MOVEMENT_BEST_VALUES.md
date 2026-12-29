# Movement best values (comparison guide, not a rule)

Survey of the third-person (and top-down / isometric) movement values our UE 5.8 C++ games used, read from code on
17 Dec 2026. Use it to compare a new or struggling game and spot values no accepted game used. A value outside
the accepted range is a lead to check, not an automatic bug: the accepted sample is small (6 CMC ground pawns).

Status comes from `python _tools/games_ledger.py list` (16 accepted; nothing is marked "rejected" there).
"Not accepted" = archived as `in progress` / `finished` without an Accepted result. "Unlisted" = archive only, not
in the ledger. "Current" = in `D:/UnrealProjects/` now. Sources read: `G:/Finished_Unreal_Projects/*/Source` and the
`Source/` inside the archive ZIPs, plus the six current games. Line numbers are those archive copies.

Related: the reviewer-complaint harvest on movement lives in `MOVEMENT_COMMON_ISSUES.md` (another session's file).

## Skipped: first-person heroes (their enemies are in the NPC table)
BarrowSun, ChoirOfTeeth, ExorcistsCut, LongbowAtTheBreach, SedanCharge, SphinxTapsTwice, TideInHerMirror (accepted);
BlossomVolley, FangsInFourFour, Lanternwake, ProbationaryHuman, SpliceSprawl, VerdictLive (not accepted);
PowderBelow (unlisted); PolarCapstan main hero (current).
Custom movers, no CharacterMovement (excluded from CMC ranges): WyrmDerby skier (accepted, own speed/turn sim,
`WDSkier.cpp:815` turn 95 deg/s ground, 40 air), GrannyHatchback scooter (accepted, `GHScooter.h:47` 21 m/s,
accel 5 m/s2), FeatherDaedalusKept bird (accepted, side view, CMC but flying tuning), DeckOfDrownedStreets boat,
SkimmingForTheSpring naiad.

---

## 1. Player hero: CharacterMovement (cm, cm/s, deg/s)

| Game | Status | View | Walk / run / sprint | MaxAccel | BrakingDecel | GroundFric | BrkFricFactor | Yaw rate | Orient to move | Step | Floor deg | JumpZ / Grav / Air | Capsule r / hh | Where |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FrostOnTheAllotment (Hettie) | **accepted** | 3rd | 165 (dash 1400 accel) | 480 | 560 | 6 (ice 1.2) | 2 (ice 0.4) | 360 (x0.45-1 loaded) | true | 16 | 40 | 0 / 1 / - | 28 / 72 | `FAHettie.cpp:26-39,191-193,301` |
| PipsPineconePicnic (Pip, squirrel) | **accepted** | 3rd | 520, x1.45 boost | 2000 | 2000 | 9 | 2 (default) | 420 | true | 30 | default | 0 / 1 / 0.45 | 36 / 78 | `PPPPip.cpp:21-41` |
| SocksAndSuspects (duck) | **accepted** | 3rd | 210 (back x0.75, side x0.7) | 1600 lock / 4000 free | 1800 lock / 4000 free | 9 | 2 (default) | custom 540 lock / 720 free | false (custom) | default | default | 260 / 1 / 0.2 | 18 / - | `SASDuckCharacter.cpp:47-60`, `SASLockOnRules.h:136-141` |
| PegasusParking (goblin) | **accepted** | iso | 470, sprint x1.55 | 2600 | 3200 | 10 | 2 (default) | 720 | true | 30 | 50 | - | 32 / 58 | `PPGoblin.cpp:22-45` |
| PegasusParking (pegasus mount) | **accepted** | iso | walk 260 / trot 440 | 760 | 1000 | 8 | 2 (default) | 210 | true | 25 | default | - | 58 / 95 | `PPPegasus.cpp:22-54` |
| FatesMiddleManager (escorted units) | **accepted** | top-down | 380 run (cap = clip 170 x 2.25) | 1800 | 2400 | default 8 | 2 (default) | 420 (cyclops 120) | true | 18 | 50 | - | per unit | `FMUnit.cpp:121-174`, `FMUnit.h:121-123` |
| ChalklineClimb (chalk stick) | not accepted | 3rd | 260 | default 2048 | 1800 | default | 2 | 480 (was 720) | true | 20 | 50 | 520 / 1.6 / 0.6 | 21 / 45 | `CCChalk.cpp:33,93-103` |
| FrameRush (porter) | not accepted | iso | 520 / 470 / 300 by load | 2600 | 2600 | 9 | sep. off | 820 | true | 45 | 50 | - | 34 / 92 | `FRPorter.cpp:57-69`, `FRTypes.h:22` |
| PatchTheColossus (keeper) | not accepted | 3rd | 520 | 2600 | 2600 | 9 | 2 | 540 | true | 30 | 50 | 0 | 36 / 82 | `PTCKeeper.cpp:37-49` |
| RampartCharge (sapper) | not accepted | 3rd | 560 / 720 sprint | 560/1.2 = 467 | 1200 | 6 | 2 | 720 | true | default | default | 640 / 1.6 / 0.35 | 46 / 94 | `RSCSapper.cpp:55-75`, `RSCSapper.h:41-45,185` |
| BalloonCorps | unlisted | top-down | 230 (carry 200) | 1400 | 1600 | 9 | 2 | 540 | true | default | default | 0 | 27 / 45 | `BCHero.cpp:15-29` |
| DrownedVigil (hero) | unlisted | 3rd | 270 | 2400 | 2600 | 9 | 2 | custom RInterpConstant | false | 50 | default | - | 36 / 90 | `DVHero.cpp:29-36,609` |
| SmudgeAndSheaf (hare) | unlisted | 3rd | 420 | 1800 | 2200 | 8 | 2 | 560 | true | 18 | 50 | 540 / 1.45 / 0.75 | 36 / 46 | `SSHare.cpp:20-67` |
| Deadstep (surveyor) | current | 3rd | 100 / 420 / 640 | 1400 | 1400 | 7 | 2 | custom 420-480 | false | 40 | 46 | 560 / 1.5 / 0.3 | 40 / 90 | `DSSurveyor.cpp:51-71,752`, `DSSurveyor.h:49-51` |
| FalseRelief (KitHero) | current | 3rd | 600 (mode 520) | 3200 (3000) | 2600 (2700) | 8 | 2 | 720 (760) | true | 50 | default | 720 / 1.8 / 0.6 | 38 / 92 | `KitHero.cpp:14-28`, `FRGameMode.cpp:52-65` |
| PriceOnYourHead (porter) | current | 3rd | 130 walk / 500 run | 4600 | 5200 | 12 | sep. 10 | 540 (was 960) | true | default | default | 520 / 2.1 / - | 38 / 92 | `POHPorter.cpp:55-73`, `POHPorter.h:33-35` |
| TwinDepthLance (knight) | current | 3rd | 520 / 720 far | 3200 | 2600 | default | 2 | 720 | true | 45 | default | 640 / 1.6 / 0.6 | 40 / 90 | `TDLKnight.cpp:48-62,147` |
| **SodiumSwell (diver)** | current | 3rd | 425 run, Shift x0.35 = 149, aim 100 | 1150 | 1700 (loaded 1100) | 8 (loaded 5) | **1** | custom 495 light / 315 loaded | false (custom) | 25 | 46 | none / 1.5 / 0.05 | 40 / 94 | `SSWDiver.cpp:14-41,139-141,478-490` |

Derived feel numbers (speed / accel = seconds to top speed; speed / braking = seconds to stop, friction ignored):
Hettie 0.34 / 0.29, Pip 0.26 / 0.26, duck 0.13 / 0.12, goblin 0.18 / 0.15, pegasus trot 0.58 / 0.44,
FMM units 0.21 / 0.16. SodiumSwell 0.37 / 0.25 (loaded 0.39).

### Seen in accepted games (CMC ground pawns: Hettie, Pip, duck, goblin, pegasus, FMM units)

| Value | Median | Range | Notes |
|---|---|---|---|
| Top ground speed | 410 | 165 - 520 | humans 165-470; sprint where present x1.45-1.55 |
| MaxAcceleration | 1700 | 480 - 2600 | duck free-look 4000 is the one higher value |
| Time to top speed | 0.24 s | 0.13 - 0.58 s | |
| BrakingDecelerationWalking | 1900 | 560 - 3200 | never 0 except deliberate dash / ice |
| Time to stop | 0.20 s | 0.12 - 0.44 s | |
| GroundFriction | 8.5 | 6 - 10 | |
| BrakingFrictionFactor | 2 | 2 - 2 | all default 2 (ice 0.4 is a deliberate surface) |
| RotationRate yaw | 420 | 210 - 720 | 210 = horse, 360 = loaded human, 720 = small fast goblin |
| bOrientRotationToMovement | true | 5 of 6 | the duck is the only custom turn (540 / 720) |
| bUseControllerRotationYaw | false | all | |
| MaxStepHeight | 27.5 | 16 - 45 | 45 = engine default |
| Walkable floor angle | 44.8 | 40 - 50 | |
| JumpZ / GravityScale | no jump / 1.0 | 0 - 260 / 1.0 | only the bird (1.75) changes gravity |
| AirControl | 0.45 | 0.2 - 0.85 | |
| Capsule radius, human-size heroes | 30 | 28 - 32 | Hettie 28, goblin 32; animals 18-58 |

---

## 2. Rotation, turning and input smoothing

| Game | Status | How the hero turns | Turn-in-place | Speed / input smoothing |
|---|---|---|---|---|
| FrostOnTheAllotment | **accepted** | CMC orient, 360 x (0.45 + 0.55 x weight); dash RInterpTo 14 | none | rate FInterpTo 5 (`FAHettie.cpp:413`) |
| PipsPineconePicnic | **accepted** | CMC orient 420 ("four-legged body swings in an arc, never spins", G-98) | turns before steps in to an action spot | clip rate FInterpTo 10 |
| SocksAndSuspects | **accepted** | custom TurnRate 540, free-look 720, lock-on max 200 (was 400, PT-29) | - | walk direction weights eased 0.2 s |
| PegasusParking | **accepted** | goblin orient 720; pegasus orient 210 ("swings round in an arc") | pegasus turn clips under 60 cm/s | - |
| FatesMiddleManager | **accepted** | orient 420 "no snap-turns from small steering wobbles"; scripted RInterpTo | - | - |
| ChalklineClimb | not accepted | 480 (C-108: 720 snapped the facing on every stick change, read as shaky) | - | - |
| PriceOnYourHead | current | 540 (960 spun him round in 5 frames) | - | MaxWalkSpeed FInterpTo |
| Deadstep | current | RInterpConstantTo 480 walk / 420 sprint | - | MaxWalkSpeed FInterpTo 6 |
| **SodiumSwell** | current | own damped turn in Tick: want = 8 x error, cap RotationRate x 1.5 (495 / 315), eased exp 16; move direction clamped to +-25 deg of facing, input x0.3 at 150 deg off (`SSWDiver.cpp:229-247,478-490`) | aim only, clips at > 75 deg (`SSWDiver.cpp:458-472`) | lean eased exp 6 |

---

## 3. Animation: clip switch, play rate, crossfade

| Game | Status | Rate formula (clamp) | Walk / run switch (cm/s) | Crossfade |
|---|---|---|---|---|
| FrostOnTheAllotment | **accepted** | speed / (132 cm per 0.8 s = 165) (0 - 2.2, dash 1 - 2.6), FInterp 5; idle mixed in by SmoothStep(6, 55) | one walk clip + idle weight, no hard switch | 0.22 |
| PipsPineconePicnic | **accepted** | walk speed / 60 (0.6 - 1.7); run speed / 520 (0.35 - 1.4), FInterp 10 | walk in 35 / out 20, run in 100 / out 80 (hysteresis, G-79) | 0.3 |
| SocksAndSuspects | **accepted** | speed / clip speed (150 F, 110 B, 100 L/R) (0.35 - 1.65: "past 1.65 a 30 fps film strobes") | walk in 20 / out 8 | 0.15 in / 0.2 out one-shots, 0.2 direction |
| PegasusParking goblin | **accepted** | walk speed / 160 (0.5 - 1.8); run speed / 470 (0.6 - 1.5) | walk > 25, run > 260 | 0.2 |
| PegasusParking pegasus | **accepted** | walk / 158 (0.15 - 1.6); trot / 348 (0.5 - 2.4); run / 600 (0.75 - 1.3) | walk > 12, trot > 170 | 0.25 - 0.3 |
| FatesMiddleManager | **accepted** | speed / 170 (0.6 - 2.25); MaxWalkSpeed capped to 170 x 2.25 so legs can keep up | - | 0.25 |
| SedanCharge bearers | **accepted** | speed / stride speed (0.2 - 2.6) | - | 0.3 |
| BarrowSun enemies | **accepted** | V x len / 110.75 cm (0.25 - 2.4) | walk / run strides 111.6 / 444 cm | - |
| Deadstep | current | speed / stride x len (0.3 - 1.5) | - | - |
| **SodiumSwell** | current | ONE shared phase for a walk+jog blend: phase += speed / lerp(117.5, 525, runAlpha) (`SSWDiverAnim.cpp:104-122`) | jog weight 0 at 70 -> 1 at 210 (`SSWDiverAnim.cpp:113`) | 0.25 - 0.35 |

### Seen in accepted games
- Play rate is always ground speed / the clip's own measured speed. Clamp floor 0.35 - 0.6 (median 0.5), ceiling 1.4 - 2.6 (median 1.7). Two accepted games name the reason for the ceiling: Pip G-130 (> 1.7 reads as scurrying), duck (> 1.65 strobes on a 30 fps film).
- The speed the hero normally walks at sits near its walk clip's native speed: Hettie 165 / 165 = 1.0x, goblin walk ref 160 inside its 25 - 260 band, duck 210 / 150 = 1.4x, Pip run 520 / 520 = 1.0x.
- Walk and run are separate clips switched at a threshold with hysteresis (Pip, duck) or a 0.2 - 0.3 s crossfade; no accepted game blends a walk and a run pose at one shared phase across a wide speed band.
- Crossfade median 0.25 s (0.15 - 0.3).
- Foot IK / foot lock: none of the accepted games uses runtime foot IK; feet stay planted because the rate matches the speed.

---

## 4. Camera (spring arm)

| Game | Status | Arm | Position lag | Rotation lag | FOV | Pitch limits |
|---|---|---|---|---|---|---|
| FrostOnTheAllotment | **accepted** | 400 | 9 | 14 | 70 | - |
| PipsPineconePicnic | **accepted** | 430 (FInterp 6 to want) | off | off | 70 | - |
| SocksAndSuspects | **accepted** | 450 | 7, max distance set | off | 70 | - |
| PegasusParking / FMM / SeedForTheSun | **accepted** | iso / top-down rigs | - | - | 42 / 30 / 38 | - |
| ChalklineClimb | not accepted | 330 | off (C-99: lag wobbled with uneven frame times) | - | 70 | - |
| PatchTheColossus | not accepted | 620 | 10 | - | 76 | - |
| RampartCharge | not accepted | 260 | 14, max 90 | off | 80 | -55 / 25 |
| SmudgeAndSheaf | unlisted | varies | 10 | - | 70 | -62 / -4 |
| Deadstep | current | 400 | 12, max 80 | - | 80 | -60 / 20 |
| FalseRelief | current | 420 / 560 | 14 / 9, max 60 -> 0 (the 60 cm clamp tugged the view at a run) | - | 78 | - |
| PriceOnYourHead | current | 330 | 26 ("the old soft lag made the body seem to float") | - | 78 | -50 / 30 |
| TwinDepthLance | current | 500 | 20, max 45 | - | 72 | - |
| **SodiumSwell** | current | 430 (300 work / 520 swell, FInterp 2.5, `SSWMode.cpp:903-905`) | off | off | 70 | none set |

Seen in accepted games: arm median 430 (400 - 450), lag 7 - 9 or off, rotation lag 14 or off, FOV 70.

---

## 5. Enemies and NPCs (AI pawns)

| Game | Status | Pawn | Speed | Accel / brake | Turn | Avoidance / path |
|---|---|---|---|---|---|---|
| BarrowSun | **accepted** (FP game) | skeleton | Speed var, accel 900 | 900 / - | custom RInterpConstant RateDeg | - |
| BarrowSun | **accepted** | golem | 210 | 600 / 1400 | - | rate tied to 110.75 cm stride |
| BarrowSun | **accepted** | runner | 300 | 1400 / 1800 | - | - |
| FatesMiddleManager | **accepted** | escorted units | 380 | 1800 / 2400 | 420 orient | own steering |
| PegasusParking | **accepted** | pegasus follower | 260 / 440 | 760 / 1000 | 210 orient | RVO off: "made the heading twitch frame to frame" (`PPPegasus.cpp:52`) |
| SedanCharge | **accepted** (FP game) | soldiers, bearers | stride-tied | - | RInterpConstant 120 - 540 | - |
| SocksAndSuspects | **accepted** | ferret | 150 + gait speeds | 1400 / 1600 | limp 240 | - |
| Lanternwake | not accepted | shade | 520 (340 stalk) | 1400 / 1600 | 320 orient | RVO on, radius 260, weight 0.5 |
| Lanternwake | not accepted | hazard walker | 150 | 900 / - | 240 orient | - |
| DrownedVigil | unlisted | pilgrim | 150 | - | 480 orient (K-74) | RVO off, MoveToActor |
| SpliceSprawl | finished | crawler | - | - | 150 / 360 retreat | - |
| SodiumSwell | current | none (no walking AI; hazards are domes, harpoons) | - | - | - | - |

Seen in accepted games: AI walkers 150 - 440, accel 600 - 1800, turn 120 - 540, RVO off where noted.

---

## 6. Red flags (only rejected / not-accepted games or bug-fix cards had these)

1. **Rotation rate over ~720 or a one-frame turn.** 960 spun the porter in 5 frames (PriceOnYourHead); 720 snapped the chalk on every stick change (ChalklineClimb C-108). Accepted max is 720, on a small fast goblin only.
2. **Rotation rate under ~200 on a hero.** Only the cyclops (120) and lock-on max (200) go lower, both deliberate heavy turns.
3. **Play rate not tied to ground speed**, or a clip played outside 0.35 - 1.7x its own speed: legs glide (too slow) or flutter / strobe (too fast). Accepted fixes: Pip G-130, duck MaxWalkRate 1.65, FMM speed cap.
4. **Braking 0 or friction 0 left on outside a dash or ice** (dash code sets them to 0 in Deadstep, PatchTheColossus, RampartCharge, DrownedVigil: always restore them).
5. **BrakingFrictionFactor below 2** (or bUseSeparateBrakingFriction with braking friction 0) without an ice surface: a stop slides.
6. **Velocity written straight into CharacterMovement** while the legs show a stand or a walk: reads as glide.
7. **Hard idle / walk switches with no hysteresis** at one speed: clips flap at the threshold (Pip G-79, Hettie R2-MOVE).
8. **Camera lag clamp hit at a normal run** (FalseRelief: 60 cm clamp tugged the view) or **very soft lag** (PriceOnYourHead: body seemed to float).
9. **RVO avoidance on a small group**: heading twitches every frame (PegasusParking).
10. **Orient-to-movement fighting a custom turn or a blend** (SodiumSwell N-42 itself; DrownedVigil and the duck turn in code instead, carefully).

---

## 7. SodiumSwell against the accepted ranges

Files: `SodiumSwell/Source/SodiumSwell/Private/` (read at commit 4f7a05f, 17 Dec 17:49).

| # | Value | SodiumSwell | Accepted | Where | Likely symptom |
|---|---|---|---|---|---|
| 1 | Leg cycle in the walk-jog band | jog blended in from 70 to 210 cm/s on one phase: at 100 / 149 / 210 / 300 cm/s the jog clip runs at 0.56 / 0.50 / 0.46 / 0.66x its own cadence, the walk part at about 0.6x | each clip at 0.5 - 1.7x its own speed, separate clips | `SSWDiverAnim.cpp:113-122` | **slow-motion legs** at any partial speed (long jog strides, slow cycle) |
| 2 | Shift walk speed vs walk clip | 0.35 x 425 = 149 cm/s; walk_relaxed native 86 cm/s -> 1.73x if the walk played alone; with the blend it is half jog | hero walk speed 1.0 - 1.4x its walk clip; ceiling 1.65 - 1.7 | `SSWPlayerController.cpp:48`, `SSWDiver.cpp:94` | sits between both clips: neither a walk nor a run reads |
| 3 | BrakingFrictionFactor | 1.0 (braking friction 8) | 2 everywhere (braking friction 12 - 20) | `SSWDiver.cpp:35` | stops slide further, feet skid on stop |
| 4 | Loaded GroundFriction | lerp to 5 with caps | 6 - 10 | `SSWDiver.cpp:139` | looser direction changes when carrying, glide |
| 5 | Turn model | orient off; own damped turn; move direction clamped to +-25 deg of facing and input cut to 0.3 at 150 deg | 5 of 6 use CMC orient-to-movement | `SSWDiver.cpp:36,229-247,478-490` | reversals slow and creep instead of turning; stick feels laggy. Rate itself (495 / 315) is inside 210 - 720 |
| 6 | Deck slide written into Velocity | adds 980 x sin(tilt) x (0.9 + 1.4 x caps/4) cm/s2 straight to CMC Velocity while tilt > 0.6 deg | no accepted game writes Velocity outside CMC for the hero | `SSWMode.cpp:384-392` | the phase advances with that speed, so legs walk while she slides (glide / flutter) |
| 7 | Moving base with no camera lag | whole rig on a Pivot moved each frame (6 cm bob + roll, `SSWMode.cpp:378-382`); boom lag off | lag off is accepted (Pip), but Pip stands on still ground | `SSWDiver.cpp:53`, `SSWMode.cpp:381-382` | view and body bob together with the deck; base moved from the game mode's Tick, so CMC may follow it a frame late (jitter) |
| 8 | Capsule radius | 40 | human heroes 28 - 32 | `SSWDiver.cpp:14` | bumps and stops on props earlier in a narrow rig |
| 9 | GravityScale | 1.5 | 1.0 (no-jump heroes) | `SSWDiver.cpp:40` | low impact: only knockback and falls |
| 10 | AirControl | 0.05 | 0.2 - 0.85 | `SSWDiver.cpp:41` | low impact: no steering in a knockback fall |
| 11 | Stride vs measured speed (check) | comment says jog measured 425.6 cm/s, the clip note says 455 cm/s with a 525 cm stride | rate = speed / measured clip speed | `SSWDiver.cpp:15,92,95` | the 525 cm stride gives 0.93x at full speed if the clip moves 455 cm/s, 1.0x if 425.6; the rates in row 1 assume 455 (7% higher if 425.6) |

Inside the accepted range (no action suggested): run speed 425, MaxAcceleration 1150 (0.37 s to speed),
braking 1700 / 1100 (0.25 / 0.39 s to stop), GroundFriction 8 unloaded, yaw 495 / 315, step 25, floor 46 deg,
crossfades 0.25 - 0.35 s, arm 430 (300 / 520), FOV 70.

Note: SodiumSwell ticks the diver in `TG_PostPhysics` (`SSWDiver.cpp:22`) and sets the actor yaw there, after
CharacterMovement has moved for the frame; accepted heroes turn through CharacterMovement or in a normal Tick.
