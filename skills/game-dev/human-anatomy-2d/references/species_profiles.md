# 2D Species & Race Anatomy Profiles

Always check a 2D character against **its own species profile** — never apply humanoid ROM limits to non-humanoid creatures.
If a character combines traits (e.g., a winged demon, a spider-taur, a crowned slime), apply every matching profile and list them in the sheet title.

---

## 1. `humanoid_chibi` (Multiple Chibi Proportion Tiers)
*Typical use:* gacha battlers, party chibi sprites, cute RPG units.
Chibi is **not** a single ratio — lock the character to its **own** tier across every frame:
- **`chibi_sd` (1.5–2 heads tall / super-deformed / Nendoroid):** tiny stubby torso and limbs, hands/feet simplified; expressive head tilt and weapon swing carry the read.
- **`chibi_classic` (2.5–3 heads tall / standard gacha chibi):** balanced cute head, clear short torso, stubby elbow/knee bends readable in profile.
- **`chibi_tall` (3.5–4 heads tall / semi-chibi):** longer limbs and more articulated shoulders/waist, allows sharper sword stances and grounded footwork while staying stylized.
- **Rules for all tiers:** Keep the character's chosen head-to-body ratio locked across every frame (no drifting from 2-head to 3.5-head mid-clip). Simplified shoulder pivots are fine; detached/floating shoulders are not. Elbows and knees still bend anatomically. Push weapon/hands clear of the oversized head, hair, or hat so limbs don't disappear behind the silhouette.
- **Common fail labels:** `HEAD RATIO DRIFT`, `TIER DRIFT`, `ARM HIDDEN`, `RUBBER BEND`, `WEAPON IN HEAD`.

## 2. `humanoid_full` (6–8 Heads Tall)
*Typical use:* realistic/anime 2D fighters, portraits, Spine rigs, key art.
- **Proportions:** Consistent limb lengths, shoulder width, torso-to-leg ratio, and hip-to-knee ratios on every frame.
- **Shoulder & clavicle:** Raise shoulder/clavicle naturally when arms lift above 30°; avoid pinned/dislocated shoulders.
- **Joint bends:** Respect natural hinges (elbow ≤ ~155°, knee ≤ ~160°, wrist ≤ ~70°, no backward bends, no twisted ankles).
- **Weight & grounding:** Center of mass stays supported over planted feet during `idle`/`walk`/`run`; feet do not ice-skate.
- **Common fail labels:** `ELBOW BACKWARD`, `WRIST TWISTED`, `SHOULDER PINNED`, `FOOT SLIDES`, `OFF BALANCE`.

## 3. `humanoid_winged_tailed` (Horned / Winged / Tailed / Beastkin Races)
*Typical use:* demons, angels, harpies, dragonkin, elves, beastkin — any humanoid with **one or more** extra traits (horns, pointed ears, wings, tails, hooves/claws). Only check the traits that the specific character actually has (e.g. a horned demon with no wings/tail is **never** flagged for missing wings or tail).
- **Inheritance:** Apply `humanoid_chibi` or `humanoid_full` for the core body **plus** the checks below.
- **Anchors:** Wings attach cleanly at upper back/scapulae; tails attach at the base of the spine/sacrum; horns/ears stay locked to the skull on turnarounds and recoils.
- **Layering & clipping:** Wings, tails, and horns never pierce the torso, arms, head, or weapon.
- **Symmetry / count:** Wing count, horn count/shape, and ear count must not morph or vanish between frames.
- **Secondary motion:** Tails and wingtips follow through 1–3 frames after torso motion instead of staying frozen stiff.
- **Common fail labels:** `WING DETACHED`, `TAIL ANCHOR DRIFT`, `HORN MISSING`, `WING CLIPS ARM`, `STIFF TAIL`.

## 4. `quadruped` (Wolves, Cats, Horses, Boars, 4-Legged Dragons)
*Typical use:* mounts, beasts, monsters, companion pets.
- **Leg anatomy:** Check whether the species is **digitigrade** (dogs/cats — high "backward-looking" hock/ankle is *correct*, not a broken knee!) or **unguligrade** (horses/deer). Never flag a normal hock as a backward knee.
- **Gait:** Walk/trot moves opposite diagonal pairs together (front-L + back-R, then front-R + back-L); gallop uses clear suspension + gather frames.
- **Spine & head:** Spine flexes smoothly with stride; head bobs subtly opposite or in rhythm with shoulder drive.
- **Common fail labels:** `EXTRA/MISSING LEG`, `SAME-SIDE GAIT`, `STIFF SPINE`, `FLOATING PAWS`.

## 5. `avian_winged` (Birds, Bats, Griffins, Flying Fairies)
*Typical use:* flying enemies, familiars, airborne bosses.
- **Wing anatomy:** Bird wings fold at three clear segments (upper arm, forearm, hand/primary feathers); bat/dragon wings show distinct thumb + stretched finger membranes.
- **Flap cycle:** Clear downstroke (full spread, pushes body up) and upstroke (slightly folded/swept back, body drops subtly).
- **Tail & feet:** Tail feathers fan for braking/turns; legs tuck during flight and extend forward before landing.
- **Common fail labels:** `MEMBRANE TEAR`, `NO UPSTROKE FOLD`, `WING ASYMMETRY`, `FEET STIFF`.

## 6. `serpentine_naga` (Snakes, Lamia, Mermaids, Eels, Worms)
*Typical use:* aquatic units, desert monsters, coiled bosses.
- **Wave motion:** Locomotion travels as a continuous S-curve wave from head/pelvis down to tail tip without abrupt flat kinks or reversing direction mid-wave.
- **Volume & taper:** Body thickness tapers smoothly toward the tail tip across every frame (no ballooning/pinching segments).
- **Coiling:** Coils overlap in consistent depth order (never Escher-looping through themselves).
- **Common fail labels:** `WAVE KINK`, `THICKNESS DRIFT`, `COIL CLIP`, `TAIL STUCK`.

## 7. `amorphous_slime` (Slimes, Ghosts, Blobs, Wisps)
*Typical use:* starter mobs, elemental spirits, cute mascots.
- **Volume conservation:** Squash wider when compressed, stretch narrower when airborne — total pixel area stays roughly constant (never shrink to half size or double unexpectedly).
- **Gravity & contact:** Resting bottom flattens slightly onto the ground line; top jiggles with secondary lag.
- **No false bone errors:** Do **not** flag missing joints, limbs, or spine bends. Check core/eye/nucleus consistency instead.
- **Common fail labels:** `VOLUME DRIFT`, `NO GROUND SQUASH`, `FLOATING CORE`, `EYE MORPH`.

## 8. `multi_limbed_insectoid` (Spiders, Crabs, Beetles, Multi-Arm Bosses)
*Typical use:* dungeon crawlers, hive enemies, raid bosses.
- **Limb count (CRITICAL):** Count every leg/arm on every frame! AI-generated sprites frequently drop from 8 legs to 6 or 7 mid-walk.
- **Gait:** Hexapods (6 legs) use alternating tripod gait (L1+R2+L3, then R1+L2+R3). Arachnids (8 legs) alternate adjacent pairs so feet never bunch on the same side.
- **Chitin segments:** Rigid segments pivot at clear joints; carapace/abdomen stays solid (no squishy rubber warping).
- **Common fail labels:** `LIMB COUNT DRIFT`, `BUNCHED LEGS`, `CARAPACE WARP`, `FLOATING LEG`.

## 9. `mechanical_construct` (Golems, Mechs, Turrets, Drones)
*Typical use:* sci-fi units, armored bosses, siege props.
- **Rigid geometry:** Armor plates, barrels, shields, and pistons stay perfectly rigid — never bend or curve like organic flesh.
- **Pivots:** Rotation happens strictly around visible hinges, joints, or ball sockets.
- **Recoil & weight:** Heavy impacts show slow wind-up, crisp recoil/exhaust kickback, and solid settled recovery.
- **Details:** Panel lines, glowing cores, and emblem/decal placement stay consistent across frames.
- **Common fail labels:** `RUBBER METAL`, `FLOATING JOINT`, `BARREL DRIFT`, `DECAL MORPH`.
