---
name: human-anatomy-2d
description: "Anatomy check for 2D characters: sprites, sheets, GIFs, chibi, portraits, Spine, pixel art. Load before making or judging any. Draws a red-pen fix list."
argument-hint: "<picture, GIF, sprite sheet or folder> [low|default|intense]"
---

# 2D Anatomy, Traits & Annotation Sheets

## Overview
A **multi-module 2D QA skill** adapted from the 3D colour sheets (`human-anatomy` skill) — covering **anatomy + character traits + expectation contract + static/anim review + red-pen markup** in one place.

Seven modules inside this skill:
1. **Species- & Art-Style-Aware Anatomy** — [references/species_profiles.md](references/species_profiles.md) (never force humanoid limits on creatures, never flag intentional exaggeration/giant/zombie/chibi proportions).
2. **2D Character Traits & Expectation Contract (`--spec`)** — [references/traits_spec.md](references/traits_spec.md) & [spec_example.json](spec_example.json) (verify every image against expected species, race, humanoid flag, horns, ears, irises, limb count, outfit, and forbidden traits; flag `MISSING TRAIT`, `DELETED IRISES`, `EXTRA TRAIT`, or `MISSING INFO`).
3. **Static Art vs Animation QA (`--mode`)** — never run animation checks (loops, ground drift, frame-edge clips) on static portraits, cards, or CGs.
4. **Red-Pen Annotation** — [scripts/annotate_2d.py](scripts/annotate_2d.py) builds numbered contact sheets, crops full-size tiles, draws non-overlapping red-pen callouts, and writes the numbered `.md` fix list + trait checklist.

5. **Puppet Rigs vs Reference Clip** — [references/puppet_rigs.md](references/puppet_rigs.md) & [scripts/compare_rig.py](scripts/compare_rig.py): build Spine / cut-out rigs that match the approved drawing, and compare them with a GIF round by round. **Read it before building or fixing any 2D rig.**

For a side-view walk or run, measure it with the `gait-color-check` skill.
6. **Pixel Art Stills** — [references/pixel_art.md](references/pixel_art.md): what to decide first, order of work, fault list, small faces, AI picture to real pixels.
7. **Pixel Animation** — [references/pixel_animation.md](references/pixel_animation.md): frames and timing per clip, fault list with causes, four-legged animals, putting clips into a game.

[scripts/pixel_check.py](scripts/pixel_check.py) measures both. **For anything in pixel art read the matching page before drawing.** A walk or run of a person: the skill `gait-color-check`.

For moving humanoids also read [references/humanoid_motion_gate.md](references/humanoid_motion_gate.md): chibi vs full proportions, weight and grounding, what may be baked into a clip, edge margins, loops, reject list.

Pipeline:
**define `spec.json` (species, race, humanoid, style, expected_traits) -> `annotate_2d.py grid --spec spec.json` -> judge every tile full-size (`tile`) against anatomy + trait contract -> add manual marks -> `annotate_2d.py draw` (red-pen PNG + `.md` fix list) -> fix/regenerate -> re-run until clean.**

## Modes: Static Art vs Animation (`--mode`)
Never judge **static character art** (Avatar, WaistUp, FullBody, SplashArt, CG, Chibi stills) as if it were an animation!
| `--mode` | When used | What checks apply |
|---|---|---|
| `static` | Still portraits, character cards, CGs, splash art, single images, or folders of mixed views (`Avatar`, `FullBody`, `WaistUp`, `Chibi`, `Splash`) | Species traits, style / chibi tier consistency, identity drift across views, hands/joints, duplicates. **Skips animation checks (loop, ground-drift, frame-sequence, and auto edge-clip flags).** |
| `anim` | Animated `.gif` / `.webp`, flat sprite sheets (`--sheet-cols`/`--sheet-rows`), or folders of sequential animation frames | Everything in `static` **plus** 4-side frame-edge clipping, ground-line contact / foot sliding, loop seam snap (`--loop`), timing/settle, limb-count drift, and baked-in external VFX. |
| `auto` *(default)* | Picks `anim` for animated GIF/WebP, sprite sheets, or `--loop`; picks `static` for single PNGs or folders containing asset names (`avatar`, `waistup`, `fullbody`, `splash`, `cg`, `portrait`, `chibi`, `card`). | Matches the detected mode. |

## Review Depth (pick one; state it in the report)
| Mode | When | What you do |
|---|---|---|
| **low** | One quick sprite/frame tweak | Changed frames only, auto boundary check + visual pass. |
| **default** | Any new or edited 2D clip, GIF, or sprite sheet | All frames in grid, species profile checklist, ground-line & margin checks, loop check for looping clips. |
| **intense** | Before shipping/recording or after a reviewer anatomy note | Every frame inspected full-size (`tile`), layered color-ID check (if Spine/cutout layers exist), weapon/prop contact pass, cross-frame identity comparison against reference. |

## Dependencies
- **Python 3** + **Pillow** (`pip install pillow`). No Blender required for 2D sprites/GIFs.
- **numpy** for `pixel_check.py`, `verify_anim_quality.py` and `compare_rig.py`.
- **The scripts only analyse and mark up.** They never edit art or rigs; fixing happens in the pixel editor, image generation, Spine, or Unity.

## Quick start
```powershell
$S="$HOME/.claude/skills/human-anatomy-2d"

# 1. Build a contact sheet from a GIF, sprite sheet, or folder of PNGs (+ optional --spec trait contract)
python "$S\scripts\annotate_2d.py" grid --input "Demon Girl/" --spec spec_demon_girl.json --species humanoid_winged_tailed --style anime_stylized --cols 3 --output out\demon_girl_sheet.png

# 2. Crop any suspicious tile at full size to judge with your eyes
python "$S\scripts\annotate_2d.py" tile --sheet out\demon_girl_sheet.png --marks out\demon_girl_sheet.marks.json --col 1 --row 0 --output out\tile_1_0.png

# 3. Draw red-pen annotations (auto + manual marks) and write the numbered fix list + trait contract (.md)
python "$S\scripts\annotate_2d.py" draw --sheet out\demon_girl_sheet.png --marks out\demon_girl_sheet.marks.json --manual out\demon_girl_sheet.manual.json --output out\demon_girl_issues.png
```

## Species & Art Style Selection (Mandatory First Step)
Always declare **both** `species` and `style` before judging a sheet. See [references/species_profiles.md](references/species_profiles.md) for full rules and fail states.

### Art styles (`--style`)
| `style` key | What is intentionally allowed (DO NOT flag!) | What still fails |
|---|---|---|
| `exaggerated_cartoon` *(default)* | Oversized hands/feet/heads/shoulders/weapons, giant hulking silhouettes, bold squash-and-stretch, expressive bends, smear frames | Cross-frame proportion drift, detached/floating parts, edge clipping, baked-in VFX, unreadable silhouette |
| `monstrous_zombie` | Giant/hulking humans, hunched/lopsided posture, twisted/dragging limbs, asymmetric bulk | Unintended limb count drift, snapping/teleporting limbs, detached parts, edge clipping, identity drift |
| `anime_stylized` | Slightly elongated limbs, dramatic camera foreshortening, oversized swords/hair, snappy smear frames | Broken tangents, floating grips, off-model face/outfit, edge clipping |
| `chibi` / `chibi_sd` / `chibi_classic` / `chibi_tall` | Chibi proportion tiers: `chibi_sd` (1.5–2 heads, Nendoroid), `chibi_classic` (2.5–3 heads, standard gacha), `chibi_tall` (3.5–4 heads, semi-chibi); giant head, stubby expressive limbs | Drifting between tiers / head-to-body ratio mid-clip, arm hidden behind big head, edge clipping |
| `pixel_art` | Simplified low-res joints, crisp pixel clusters, bold iconic silhouettes | Stray orphan pixels, inconsistent palette, edge clipping, mixels |
| `realistic` | Strict natural proportions and joint ROM limits | Backward bends, unnatural scaling, floating/sliding feet, clipping |

> **Golden Rule:** Judge **consistency against the character's own design and style**, not against real-world human realism. If a human is *supposed* to be a huge exaggerated zombie or brute, giant proportions and crooked posture are a **feature**, not a bug!

### Species profiles (`--species`)

| `species` key | Covers | Key anatomy focus |
|---|---|---|
| `humanoid_chibi` | 2–3 head tall gacha/RPG sprites | Locked head-to-body ratio, clear silhouette away from big head/hair, correct hinge bends |
| `humanoid_full` | 6–8 head tall anime/realistic 2D | Clavicle lift above 30°, natural joint ROM, balanced center of mass |
| `humanoid_winged_tailed` | Demons, angels, harpies, dragonkin, beastkin | Wings/tails/horns anchored consistently, never clip head/torso, clear left/right pairing |
| `quadruped` | Wolves, cats, horses, boars, 4-legged dragons | Opposite-pair gait, digitigrade/unguligrade leg bends, spine flex |
| `avian_winged` | Birds, bats, griffins, fairies | Upstroke/downstroke wing silhouette, wrist-fold hinge, tail balance |
| `serpentine_naga` | Snakes, lamia, mermaids, eels, worms | Continuous S-curve wave propagation, no abrupt kinks or missing segments |
| `amorphous_slime` | Slimes, ghosts, blobs, wisps | Volume conservation (squash-and-stretch), soft gravity base, no rigid bone bends |
| `multi_limbed_insectoid` | Spiders, crabs, beetles, multi-arm bosses | Consistent limb count across frames, alternating tripod/wave gait, segmented chitin joints |
| `mechanical_construct` | Golems, mechs, turrets, drones | Rigid segment pivots (zero rubber bending), consistent bolts/panels, recoil recovery |

*(Mixed species — e.g. a spider-centaur or winged slime — combine the relevant profiles and note both in the header.)*

## Optional Flat-Color Layer Convention (For Layered / Spine / Cutout 2D Rigs)
When checking articulated 2D rigs (Spine JSON or multi-layer PSD/PNG cutouts), render an optional flat-color pass matching the 3D colour-sheet scheme so overlapping limbs stay unmistakable:
- **Left arm** (far/back or anatomical L): dark red / red / pink (upper / fore / hand)
- **Right arm** (near/front or anatomical R): dark blue / blue / light blue
- **Left leg**: orange shades · **Right leg**: green shades
- **Torso / core**: white · **Head / horns / hair**: beige / warm cream
- **Wings / tail / extra limbs**: purple / cyan / magenta (distinct per pair)
- **Props / weapons**: gold · **Other characters / mounts**: neutral grey

## Utility Scripts
| Command | Does | Writes |
|---|---|---|
| `annotate_2d.py grid --input P --species S [...] --output OUT` | Builds a numbered frame grid from a `.gif`, sprite sheet (with `--sheet-cols`/`--sheet-rows`), or PNG folder; draws optional ground line & margin guides; auto-measures edge clipping, empty frames, foot-ground drift, and loop seam jump. | `OUT` + `OUT.marks.json` |
| `annotate_2d.py tile --sheet S --marks M --col C --row R --output P` | Crops one tile at full resolution for eye review. | `P` |
| `annotate_2d.py draw --sheet S --marks M [--manual M2] [--drop-kind K...] --output P` | Merges auto + manual marks, assigns one number per distinct fault, places non-overlapping red-pen cards with arrows, outputs fix list. | `P` + `P.md` |
| `annotate_2d.py draw ... --notes side` | Same, with only numbers on the figure and the notes in a column beside it. Use it for one large figure or 4+ marks. | `P` + `P.md` |
| `pixel_check.py still P [--colors 32]` | Soft pixels, too many colours, pure black, mixed pixel sizes, stray pixels. | text, exit code 1 on faults |
| `pixel_check.py anim P [--loop] [--hop] --out OUT` | The same per frame, plus head snapping sideways, moving foot line, size pulses, colour flicker, equal or mirrored frames, loop seam. Trimmed frames are placed bottom centre, as a game would. | `OUT` numbered sheet with a centre line |
| `verify_anim_quality.py --input GIF [--loop]` | Stray pixels, green fringe and outline shimmer in smooth (not pixel) animations. | text |
| `compare_rig.py --ref DIR --rig DIR --output OUT` | Compares rig frames with reference frames of the same loop: outline match, outline gap, travel and timing per body band. | `OUT_strip.png` + `OUT.json` |

## Workflow
1. **Pick `species`, `style` & clip type** (`idle`, `walk`, `run`, `attack`, `cast`, `ultimate`, `hit`, `death`, `loop` yes/no).
2. **Generate grid** (`annotate_2d.py grid`). Review the console `FINDINGS` summary.
3. **Inspect every tile full-size** (`annotate_2d.py tile`) using [references/checklist.md](references/checklist.md) and the matching profile in [references/species_profiles.md](references/species_profiles.md).
4. **Add manual marks** in `<sheet>.manual.json` for faults only eyes catch (wrong joint direction, disappearing horns/wings, weapon piercing palm, baked-in hit sparks, identity drift). Drop false auto marks with `--drop-kind`.
5. **Draw annotated sheet** (`annotate_2d.py draw`) and deliver both the `_issues.png` and `_issues.md` fix list.
6. **Re-check after fixes:** regenerate and re-run until the sheet has zero marks.

## Common Mistakes
- **Forcing humanoid rules onto creatures:** never flag a slime for "no knee bend" or a quadruped for "backwards ankle" when it's digitigrade.
- **Forcing realism onto exaggerated art:** never flag a giant/hulking brute, oversized weapon, or hunched zombie pose as "unrealistic proportions" when `--style` is `exaggerated_cartoon` or `monstrous_zombie`. Only flag **consistency drift, clipping, detached parts, edge cuts, baked VFX, or unreadable silhouettes**.
- **Trusting auto marks alone:** pixel-margin checks catch edge clipping and empty frames, not bad anatomy, weapon tangents, or morphing outfits.
- **Centring trimmed frames by their box:** a swinging tail or arm then pushes the head and body the other way. One canvas and one pivot between the feet for the whole clip.
- **Checking frames but not the game:** view flicker, sliding feet and stuck mid-step poses come from the game code. Walk in a circle and stop in every direction.
- **Forgetting non-ASCII paths on Windows:** keep output paths clean ASCII when invoking from scripts.
- **Baked-in external VFX:** hit sparks, floor tiles, enemy slash marks, and screen shake belong in engine layers, not inside the character clip.

## Full description (for search)
The one 2D anatomy skill. Load when the person types /human-anatomy-2d, or before making, approving or judging any 2D character - sprite, sprite sheet, GIF, chibi, portrait, card, CG, splash art, Spine or cut-out rig - humanoid or creature. Checks anatomy by species and art style (chibi and exaggerated art are never judged as realistic), expected traits (horns, irises, limb count, outfit), frame edges, foot sliding and loops, and draws a red-pen sheet with a numbered fix list. Also load it before making, converting, animating or judging pixel art: mixed pixel sizes, colours, small faces, frame timing, heads that snap left and right, view flicker, animal gaits, with a script that measures them. For 3D bodies, rigs and clips use human-anatomy; for 2D levels use world-logic-2d.
