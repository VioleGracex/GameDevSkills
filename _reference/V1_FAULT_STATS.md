# V1 fault statistics: what our games had to fix, by category

Built 14 Dec 2026 by lane 7 from every game's `Docs/coordination/tasks.json` (archive on F:/UnrealArchive, `_library/Reuse`, and the 10 games in the folder) and every moderator round in `<Game>/_prompts/`. Rebuild the numbers with `python _tools/v1_gate.py stats` after new rounds. `V1_ACCEPTANCE_CHECKLIST.md` turns each category into checks.

- Games read: **43** (31 accepted, 10 in the folder now, 2 other archived). Missing: **USER_NOT_FOUND** (accepted 21 Nov): no project folder on C: or F:, so its cards are not counted.
- Cards read: **4312**. Fix cards (a card that corrects a fault, not one that builds a feature): **1673**.
- A fix card is sorted by keywords in its title (then its note). *Primary* = the first category in priority order (depth fighting before flicker before clipping, and so on), so each card counts once. *Any* = every category it mentions. Keyword sorting is rough (about 1 card in 10 lands in a neighbouring category); the order of the top categories is stable under every variant tried.
- *Moderator points* = points in the 24 moderator rounds read word for word (each numbered or separate complaint counted once).

## 1. Categories, most frequent first

| # | Category | Fix cards (primary) | Cards mentioning it (any) | Games with it | Moderator points |
|---|---|---|---|---|---|
| 1 | animation/anatomy/hands | 338 | 725 | 40 | 18 |
| 2 | clipping/intersection | 220 | 245 | 39 | 11 |
| 3 | UI/text | 116 | 239 | 30 | 11 |
| 4 | controls/input/camera | 108 | 200 | 30 | 4 |
| 5 | low-poly/low-res assets & materials | 104 | 132 | 32 | 22 |
| 6 | lighting/exposure/dark | 95 | 146 | 32 | 4 |
| 7 | autoplay/soft-lock | 93 | 122 | 33 | 1 |
| 8 | floating/grounding | 88 | 102 | 30 | 3 |
| 9 | flicker/shimmer | 87 | 91 | 30 | 11 |
| 10 | world density/environment | 87 | 377 | 25 | 13 |
| 11 | spawning/pop-in | 51 | 79 | 23 | 3 |
| 12 | depth fighting | 46 | 47 | 20 | 3 |
| 13 | other | 45 | 45 | 21 | 0 |
| 14 | build/tooling (not visible) | 42 | 42 | 21 | 0 |
| 15 | sound | 40 | 68 | 22 | 2 |
| 16 | art style vs idea | 39 | 51 | 21 | 6 |
| 17 | run length/pacing/difficulty | 31 | 80 | 18 | 8 |
| 18 | physics/movement feel | 21 | 127 | 18 | 2 |
| 19 | story/stakes/intro/ending | 20 | 113 | 17 | 2 |
| 20 | packaging/licences | 2 | 24 | 2 | 1 |

Moderator weight is not the same as card count: **asset quality (22 points)**, **world too empty (13)**, **flicker (11)** and **art style (6, each one blocking acceptance for 2+ rounds)** are what moderators send back most, while animation and clipping are what we fix most ourselves before they see it.

## 2. Top repeated faults (finer clusters, by title)

| # | Fault | Cards | Games | Moderator-tagged cards | Example cards |
|---|---|---|---|---|---|
| 1 | Body/prop clipping into walls, furniture, ground or another body | 205 | 38 | 4 | AuditorBelow:A-12, AuditorBelow:A-19, AuditorBelow:A-31, BalloonCorps:B-8 |
| 2 | Props or characters floating, sunk, or unsupported; feet sliding | 151 | 36 | 4 | AuditorBelow:A-22, AuditorBelow:A-28, AuditorBelow:A-43, BalloonCorps:B-49 |
| 3 | Hands/props: hand misses the grip, prop through hand/body, arm stretched or twisted | 96 | 30 | 5 | AuditorBelow:A-12, AuditorBelow:A-31, AuditorBelow:A-38, AuditorBelow:A-39 |
| 4 | Flicker/shimmer: thin lines, borders, shadows, outlines crawling in motion | 85 | 31 | 6 | BalloonCorps:B-38, BalloonCorps:B-50, BarrowSun:FB-74, ChalklineClimb:C-26 |
| 5 | World too empty/bland: sparse dressing, empty background or horizon | 85 | 28 | 6 | BarrowSun:FB-4, BarrowSun:FB-28, BlossomVolley:B-46, ChalklineClimb:C-12 |
| 6 | Camera blocked, inside walls, too low/close, jumpy or hero out of frame | 45 | 17 | 0 | AuditorBelow:A-34, ChalklineClimb:C-39, ChalklineClimb:C-82, DeadboltMotel:DM12-1 |
| 7 | Autoplay stuck / soft-lock | 45 | 20 | 2 | BalloonCorps:B-53, BarrowSun:P0-1b, BarrowSun:FIX-H, BarrowSun:FB-47 |
| 8 | Depth fighting / see-through surfaces / objects visible through walls | 41 | 17 | 2 | BalloonCorps:B-37, BalloonCorps:B-44, DeadboltMotel:DM9-4, DeadboltMotel:DM12-1 |
| 9 | Sound missing, noisy, static, out of sync or flat | 41 | 22 | 2 | AuditorBelow:A-18, BalloonCorps:B-55, BarrowSun:FB-49, ConcourseRepo:C-07 |
| 10 | UI overlap, unreadable, too small, too short on screen or generic | 40 | 22 | 2 | AuditorBelow:A-25, AuditorBelow:A-28, BalloonCorps:B-35, BlossomVolley:B-72 |
| 11 | Low-poly, generic, blocky or low-res assets / bad materials | 39 | 23 | 5 | BlossomVolley:B-45, ChalklineClimb:C-18, DeadboltMotel:DM12-4, DeadboltMotel:DM12-5 |
| 12 | Pop-in / things appearing or vanishing without a cause | 37 | 19 | 3 | BarrowSun:FB-5, BarrowSun:FB-79, ChalklineClimb:C-37, ChalklineClimb:C-75 |
| 13 | Character/body animation looks stiff, shaky, unnatural or pops between clips | 36 | 19 | 6 | AuditorBelow:A-9, AuditorBelow:A-30, BarrowSun:FB-52, ChalklineClimb:C-54 |
| 14 | Controls: wrong direction, low sensitivity, unresponsive, click lands wrong | 30 | 15 | 3 | BarrowSun:FB-54, ConcourseRepo:C-15, DeadboltMotel:DM8-1, DeadboltMotel:DM10-9 |
| 15 | Too dark / washed out / lights popping or black frames | 22 | 13 | 1 | BarrowSun:FB-50, BarrowSun:FB-85, ChalklineClimb:C-103, DeckOfDrownedStreets:F-4 |
| 16 | Art style does not match the idea JSON | 19 | 11 | 4 | AuditorBelow:A-27, BalloonCorps:B-52, BlossomVolley:B-43, ChalklineClimb:C-18 |
| 17 | Run too long/short or too easy/hard; weak stakes | 19 | 14 | 1 | DeadboltMotel:DM11-1, DeckOfDrownedStreets:G-70, DeckOfDrownedStreets:T-4, DeckOfDrownedStreets:L-1 |
| 18 | Licence/asset-library file missing or wrong | 6 | 4 | 1 | FrameRush:K-18, FrostOnTheAllotment:F-13, FrostOnTheAllotment:R-4, FrostOnTheAllotment:FIX-1 |

## 3. What moderators sent back (24 rounds, 19 games)

| Category | Moderator words (short) | Games |
|---|---|---|
| Asset quality | "car model quality, sharp edges"; "assets can get better"; "faceless hooded mannequin figures"; "ammo boxes look like white chalk"; "leaves look flat painted"; "too blurry"; "socks look flat"; "fruits merged, as if melted" | ExorcistsCut x3, FeatherDaedalusKept, GrannyHatchback, VerdictLive, DeadboltMotel, NightLoom, SmudgeAndSheaf x2, SocksAndSuspects, PipsPineconePicnic, PowderBelow, WyrmDerby, SkimmingForTheSpring, PegasusParking |
| World empty or dead | "lot feels empty"; "far land is empty"; "add more clouds, increase asset density"; "forest lacks animation"; "big plants look still"; "cars barely seen, make the road feel alive"; "ending background plain" | ExorcistsCut x2, GrannyHatchback, FeatherDaedalusKept, SkimmingForTheSpring, SmudgeAndSheaf, NightLoom, DeadboltMotel x2, BarrowSun, WyrmDerby |
| Animation | "movement feels shaky"; "squirrel stiff, hopping unnatural"; "ball flies into the hand"; "walking looks awkward"; "pull looks like push"; "crash, fall, burn animations"; "diving animation" | ChalklineClimb, PipsPineconePicnic, PowderBelow, SmudgeAndSheaf, AuditorBelow, WyrmDerby, SkimmingForTheSpring x3, BarrowSun |
| Flicker / render glitch | "flicker lasts a few seconds"; "evidence paper glitching"; "stutter at 1:37"; "black lines on roof"; "border lines flicker at distance"; "wire shadow flickering"; "web looks sharp cut, broken" | ChalklineClimb, ExorcistsCut, FatesMiddleManager, DeadboltMotel x2, SkimmingForTheSpring, NightLoom |
| Clipping / overlap | "flowers overlapped as player walks"; "weapon overlaps hand"; "moss overlapping rock"; "horse clipping"; "lily pads phase through water"; "hands through rod"; "stair clips pool side"; "bar clips ground" | FatesMiddleManager, SkimmingForTheSpring, AuditorBelow, DeadboltMotel, NightLoom |
| UI / readability | "tag overlaps monitor"; "intro 1 s, too short"; "results 2.5 s, hold 5 s"; "UI needs significant improvement"; "banner on top of owl"; "grabbable things look like props, add glow"; "stone not visible"; "ring hit not indicated" | VerdictLive, WyrmDerby, NightLoom, SocksAndSuspects, IndigoTorcRun, SkimmingForTheSpring x2 |
| Gameplay stakes and depth | "no penalty for innocents"; "rarely in danger"; "complexity needs to be improved"; "more traps"; "favour gained a lot"; "gap unrecoverable"; "hard to play" | ExorcistsCut, FeatherDaedalusKept, WyrmDerby, FatesMiddleManager, VerdictLive, TideInHerMirror, PowderBelow |
| Art style vs idea JSON | "brief is papercraft, it's realistic"; "teal and sepia, not neon synthwave"; "brief wants comic panel look, only the UI has it"; "brief calls for liquid chrome, reads as flat marble"; "lighting not consistent with the art style" | BalloonCorps, VerdictLive, DeadboltMotel x2, IndigoTorcRun, SkimmingForTheSpring |
| Lighting | "lights turn off or on as you get close"; "some areas quite dark"; "washed out"; "reflections hide the rings" | BarrowSun, PegasusParking, SkimmingForTheSpring x2 |
| Floating / see-through | "rod floating"; "items floating"; "objects look see-through"; "objects visible through the wall"; "fruits placed on the surface" | SocksAndSuspects x2, SmudgeAndSheaf, PegasusParking, PipsPineconePicnic |
| Camera | "low vantage point, scale unnatural"; "keep camera smooth"; "camera doesn't zoom to show throws"; "pull the camera back so the owl reads" | ExorcistsCut, SocksAndSuspects, SkimmingForTheSpring, NightLoom |
| Other | static noise in background (sound); sound effects weak (sound); only the win shown, add a loss; autoplay stuck; wrong licence file | BarrowSun, VerdictLive, BalloonCorps, ChalklineClimb, NightLoom |

## 4. Fix cards per game (primary category)

Columns: Anim = animation/anatomy/hands, Clip = clipping/intersection, UI = UI/text, Ctrl = controls/input/camera, Asset = low-poly/low-res assets & materials, Light = lighting/exposure/dark, Auto = autoplay/soft-lock, Float = floating/grounding, Flick = flicker/shimmer, World = world density/environment, Spawn = spawning/pop-in, Depth = depth fighting, Oth = other, Build = build/tooling (not visible), Snd = sound, Style = art style vs idea, Pace = run length/pacing/difficulty, Phys = physics/movement feel, Story = story/stakes/intro/ending, Lic = packaging/licences.

| Game | Status | Cards | Fix | Anim | Clip | UI | Ctrl | Asset | Light | Auto | Float | Flick | World | Spawn | Depth | Oth | Build | Snd | Style | Pace | Phys | Story | Lic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SocksAndSuspects | accepted | 211 | 134 | 23 | 14 | 22 | 26 | 4 | 1 | 11 | 6 | 2 | 5 | 3 | 1 | 1 | 6 | 3 |  | 3 |  | 2 | 1 |
| DeckOfDrownedStreets | accepted | 301 | 117 | 13 | 31 | 2 | 4 | 3 | 9 | 4 | 9 | 11 | 4 | 5 | 8 | 3 | 3 | 1 | 2 | 4 |  | 1 |  |
| SkimmingForTheSpring | accepted | 212 | 90 | 19 | 6 | 6 | 7 | 8 | 11 | 3 | 2 | 3 | 15 |  | 1 |  | 2 |  | 3 | 1 | 1 | 1 | 1 |
| PowderBelow | accepted | 159 | 81 | 17 | 7 | 13 | 9 | 1 | 3 | 1 | 8 | 3 | 7 | 2 | 1 | 1 |  | 4 | 2 | 2 |  |  |  |
| PipsPineconePicnic | accepted | 205 | 74 | 34 | 18 |  | 2 | 2 | 2 | 1 | 2 | 1 | 4 | 3 |  | 2 |  |  | 1 | 1 |  | 1 |  |
| ExorcistsCut | accepted | 116 | 67 | 8 | 4 | 6 | 2 | 9 | 6 | 5 | 1 | 8 | 4 |  |  | 4 | 4 | 1 |  | 1 | 1 | 3 |  |
| FatesMiddleManager | accepted | 176 | 66 | 9 | 13 | 2 | 4 | 5 | 3 | 4 | 2 | 6 | 3 | 4 | 2 | 1 | 1 |  | 4 | 2 | 1 |  |  |
| PegasusParking | accepted | 155 | 64 | 18 | 4 | 2 | 5 | 1 | 4 | 5 | 1 | 1 | 2 | 1 | 8 | 2 | 2 | 4 | 2 | 2 |  |  |  |
| VerdictLive | accepted | 122 | 55 | 9 | 1 | 9 | 5 | 4 | 1 | 4 | 2 |  | 5 | 3 |  | 5 | 1 | 2 | 1 | 3 |  |  |  |
| ChalklineClimb | accepted | 112 | 54 | 13 | 9 | 6 | 2 | 3 | 1 | 2 | 3 | 5 | 2 |  |  | 2 | 3 |  | 1 |  | 2 |  |  |
| SedanCharge | accepted | 175 | 54 | 16 | 7 | 2 | 3 | 5 | 5 | 2 | 2 |  | 3 | 2 | 1 | 1 | 1 | 2 |  | 1 |  | 1 |  |
| DrownedVigil | accepted | 87 | 53 | 21 | 9 | 5 | 3 | 2 | 1 | 4 |  | 1 | 2 | 3 |  |  |  | 1 |  |  | 1 |  |  |
| FeatherDaedalusKept | accepted | 150 | 52 | 8 | 4 | 3 |  | 5 | 4 | 3 | 4 | 1 | 5 |  | 1 | 5 | 3 | 1 |  | 3 | 1 | 1 |  |
| DeadboltMotel | current | 64 | 50 | 8 | 2 |  | 3 | 2 | 3 | 3 | 3 | 7 | 2 | 4 | 2 | 2 | 1 | 2 | 5 |  | 1 |  |  |
| Lanternwake | accepted | 154 | 47 | 6 | 1 | 2 | 2 | 6 | 5 | 1 | 7 | 5 | 3 | 3 |  |  | 1 | 1 | 1 | 2 |  | 1 |  |
| ProbationaryHuman | accepted | 100 | 47 | 5 | 3 | 4 | 2 | 2 | 1 | 4 | 5 | 3 | 1 | 1 | 6 |  | 1 | 1 | 3 | 1 | 3 | 1 |  |
| SphinxTapsTwice | accepted | 109 | 47 | 6 | 4 | 6 | 1 | 4 | 5 |  | 6 |  | 2 |  | 2 | 1 | 3 | 5 |  | 1 |  | 1 |  |
| WyrmDerby | accepted | 186 | 47 | 6 | 10 | 2 | 2 | 4 | 1 | 3 | 3 |  | 2 | 3 | 3 | 2 | 1 | 1 | 2 | 1 | 1 |  |  |
| TideInHerMirror | accepted | 109 | 45 | 9 | 3 | 2 | 2 | 7 | 4 | 2 | 1 | 2 | 2 | 2 |  | 1 | 1 | 3 | 1 | 1 | 1 | 1 |  |
| BarrowSun | accepted | 143 | 44 | 10 | 6 | 1 |  | 3 | 7 | 5 |  | 1 | 4 | 1 |  | 2 | 1 | 1 |  |  | 1 | 1 |  |
| LongbowAtTheBreach | accepted | 134 | 43 | 10 | 8 | 2 | 2 | 1 | 3 | 7 | 2 | 2 |  | 1 | 1 | 3 |  |  |  | 1 |  |  |  |
| RampartCharge | accepted | 97 | 40 | 7 | 8 | 1 | 5 | 6 | 2 | 2 | 1 |  |  | 2 | 2 | 1 |  |  | 1 | 1 | 1 |  |  |
| BlossomVolley | accepted | 95 | 27 | 10 | 4 | 2 | 1 | 2 |  | 1 |  |  | 3 |  |  | 2 |  |  | 1 |  | 1 |  |  |
| FrostOnTheAllotment | accepted | 111 | 26 | 6 | 7 | 1 |  | 2 |  | 1 | 5 |  |  |  |  |  | 1 | 1 |  |  | 1 | 1 |  |
| PatchTheColossus | accepted | 94 | 26 | 2 | 5 | 5 | 1 | 3 | 1 | 2 | 1 | 1 |  | 2 | 1 |  |  | 1 | 1 |  |  |  |  |
| AuditorBelow | current | 49 | 23 | 6 | 9 |  | 2 |  | 1 |  | 3 |  |  |  |  |  |  | 1 | 1 |  |  |  |  |
| BalloonCorps | accepted | 56 | 21 | 3 | 1 | 1 |  | 1 | 1 | 2 | 1 | 2 |  |  | 2 | 3 |  | 1 | 3 |  |  |  |  |
| FangsInFourFour | accepted | 64 | 19 | 5 | 4 | 2 | 2 | 1 | 1 |  | 1 |  | 1 |  |  |  |  | 1 |  |  | 1 |  |  |
| LevelMinusFour | archived | 57 | 18 |  | 1 | 3 | 2 | 1 | 1 | 2 | 3 | 1 |  |  | 1 |  | 1 |  |  |  | 1 | 1 |  |
| FrameRush | archived | 37 | 17 | 7 |  |  |  | 3 | 2 |  |  | 2 |  |  |  |  | 3 |  |  |  |  |  |  |
| GrannyHatchback | accepted | 66 | 17 | 2 | 1 | 1 | 1 | 1 |  | 1 |  | 3 | 3 | 1 |  |  | 2 |  |  |  |  | 1 |  |
| NightLoom | current | 51 | 17 | 4 | 3 | 1 |  | 1 | 2 |  | 1 | 1 | 2 | 1 | 1 |  |  |  |  |  |  |  |  |
| SmudgeAndSheaf | accepted | 30 | 16 | 2 | 1 |  | 3 |  | 1 | 3 | 1 |  | 1 |  |  |  |  | 2 | 1 |  |  | 1 |  |
| SpliceSprawl | accepted | 65 | 14 | 1 | 2 |  | 2 |  |  | 1 |  | 6 |  | 1 | 1 |  |  |  |  |  |  |  |  |
| IndigoTorcRun | current | 38 | 13 |  | 3 |  | 2 |  | 1 | 1 |  | 2 |  |  |  |  |  |  | 2 |  | 1 | 1 |  |
| ChoirOfTeeth | accepted | 55 | 10 | 2 | 1 | 1 | 1 |  | 2 |  | 1 | 1 |  |  |  |  |  |  |  |  | 1 |  |  |
| ConcourseRepo | current | 19 | 8 | 1 | 3 |  |  |  |  | 1 |  | 1 |  | 2 |  |  |  |  |  |  |  |  |  |
| SeedForTheSun | accepted | 60 | 8 | 3 | 1 |  |  | 2 |  |  | 1 |  |  |  |  |  |  |  | 1 |  |  |  |  |
| SpringbladeGauntlet | current | 21 | 7 | 3 | 1 |  |  |  |  |  |  | 2 |  | 1 |  |  |  |  |  |  |  |  |  |
| HeckleTheOracle | current | 22 | 5 | 2 |  |  |  |  |  | 1 |  |  |  |  | 1 | 1 |  |  |  |  |  |  |  |
| SixChargesOfPowder | current | 24 | 5 | 3 | 1 | 1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| PlumbRidiculous | current | 9 | 3 | 1 |  |  |  |  |  | 1 |  | 1 |  |  |  |  |  |  |  |  |  |  |  |
| TerracottaTail | current | 12 | 2 |  |  |  |  |  |  |  |  | 2 |  |  |  |  |  |  |  |  |  |  |  |

## 5. What the accepted games did right (turned into positive checks)

Compared the last rounds of accepted games with the rejected rounds before them, and with today's games:
- **Every far view is dressed.** GrannyHatchback, ExorcistsCut and FeatherDaedalusKept were accepted only after a density pass that filled the horizon and the far land (hills, fences, trees, clouds). Check WD-1/WD-2.
- **Something moves in every frame.** NightLoom (wind in ferns), DeadboltMotel (cars passing close), SkimmingForTheSpring (forest sway) passed once the background moved. Check WD-3.
- **Hero and key assets rebuilt to a shipped-game bar.** ExorcistsCut cars (smooth, detailed), PegasusParking pegasus, VerdictLive couriers (faces, distinct silhouettes) and SedanCharge (artist base body, real houses instead of grey boxes). Check AQ-1..AQ-3.
- **Signature style in shared materials and post-process, not in single textures.** BalloonCorps passed with paper folds and felt on every surface; the rejected round had the style only in the UI (DeadboltMotel round 5). Check AS-1..AS-3.
- **Flicker fixed by settings and measured in motion.** DeadboltMotel (TSR, pinned shadow sizes, ink fade) measured 2.8% to 0.75% with `pan_flicker.py`. Check FL-1..FL-3.
- **Interactions planned in the target's frame** (paired-move method, PowderBelow PT27) and played through AnimCrossfade: hands meet grips, nothing appears in a hand. Check AN-2, AN-5.
- **Readable stakes**: penalties on screen (ExorcistsCut), a real loss shown (BalloonCorps), results held 5 s (VerdictLive). Check UI-5, RL-2, RL-4, ST-1.

