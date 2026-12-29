# Clip catalogue and smart search: design spec (not built)
One table of every ready-made clip we may legally use, with a search that understands what you mean ("pegasus gallop", "skim a stone"). Rung 1 of the playbook ladder starts here, so nobody hand-keys a horse walk that Mesh2Motion already has.

## Why
- PegasusParking: you said "it has horse animations"; the horse legs were patched by hand. Mesh2Motion ships **14 horse clips** (walk, trot, run, rear, kick, turn-left/right, idle, eating, lay-to-idle…).
- SkimmingForTheSpring: the throw was hand-keyed. Mesh2Motion has 5 throws (grenade, knife, spear, overhand, throw-object); Quaternius UAL2 has `OverhandThrow`.
- The same `UAL1_Standard.glb` was downloaded separately into Lanternwake, PegasusParking and SedanCharge. Nobody knew what we already had.

## What we already have (counted 30 Nov 2026)
| Library | Where | Rigs | Clips | Licence | Previews |
|---|---|---|---|---|---|
| Mesh2Motion (AI build's library, not gen-AI) | `D:\3DApps\Mesh2Motion_AI-win32-x64\resources\app.asar` → `/dist/assets/<rig>/animations/*.glb` | human 250, fox 21, horse 14, dragon 12, spider 11, kaiju 10, bird 9, snake 8, shark 7 | **342** | CC0 / MIT (`/LICENSE-CC0.MD`, `/LICENSE-MIT.MD`) | 684 mp4 in `/dist/animpreviews/<rig>/` |
| Mesh2Motion variations | same, `/variations/` | fox → cat, dog, horse, panda; bird → eagle, seagull; shark → whale; kaiju → trex; human → 29 bodies | meshes, share the rig's clips | CC0 / MIT | — |
| Quaternius UAL1 Standard | `Lanternwake/asset-library/Animations/Quaternius/UniversalAnimationLibrary/UAL1_Standard.glb` (+ `_RM` root-motion) | human | 43 | CC0 | — |
| Quaternius UAL2 Standard | `G:\not_finished_UE5\CombatMegaPack\asset-library\Animations\UAL2\source\UAL2_Standard.glb` (+ `_RM`) | human | 43 | CC0 | — |
| UE template | engine `Templates/TP_ThirdPerson` content | UE mannequin | about 10 [estimate] | UE content | — |
| Our own clips | every `<Game>/asset-library/Animations/**` | per game | scanned | per manifest | — |
| **Banned, indexed only to refuse** | `D:\3DApps\MixamoLibrary\` | — | hashed | Mixamo terms | — |

## Form
`D:\UnrealProjects\_tools\clip_catalog\`:
- `build_catalog.py`: scans the sources above and writes `clip_catalog.sqlite` (SQLite FTS5) and `clip_catalog.json`. It reads the asar header directly (no unpacking) and reads glTF animation names from the GLB JSON chunk. Rerun when a library changes. It takes about a minute and is not a heavy job.
- `clip_search.py "<words>" [--rig horse] [--loop] [--rm] [--top 10]`: ranked results.
- `clip_extract.py <clip_id> --game <Game>`: copies the GLB into `<Game>/asset-library/Animations/<Library>/<rig>/` and adds the manifest + CREDITS entry (source, licence, author) in the same step.
- Later, a `search_clips` tool in Full Body Studio, so `retarget_clip` takes a catalogue id.

## One row per clip
| Field | Example |
|---|---|
| `id` | `m2m/horse/trot` |
| `library` | Mesh2Motion |
| `rig` / `body` | horse / quadruped |
| `name`, `tags` | trot · locomotion, gait, loop |
| `frames`, `fps`, `seconds`, `loop`, `root_motion` | 24, 30, 0.8, yes, no |
| `licence`, `licence_file` | CC0 · `/LICENSE-CC0.MD` |
| `source` | asar path or file path |
| `preview` | `/dist/animpreviews/horse/dark_Trot.mp4` |
| `sha1` | content hash: finds duplicates, and refuses any file whose hash matches the banned Mixamo set |
| `used_in` | games whose asset-library already holds it |

## Smart search
1. **Species → rig.** horse, pony, pegasus, donkey, deer, zebra → `horse`. dog, cat, wolf, fox, panda, ferret, squirrel → `fox`. eagle, gull, duck, pigeon, owl → `bird`. fish, whale, dolphin → `shark`. lizard, dinosaur, t-rex → `kaiju`. Humans, robots, goblins and other humanoids → `human` + UAL.
2. **Verb synonyms.** gallop → run; canter → trot/run; skim, toss, pitch, lob → throw (grenade-throw, knife-throw, OverhandThrow); strike, slash → sword/dagger/attack; flap, soar → flap/glide/fly.
3. **Ranking.** FTS5 match on name + tags + synonyms, then fuzzy match (difflib) for typos. A rig match ranks first, and loops are preferred when the query says walk/run/idle.
4. **Output.** For each hit: id, library, rig, seconds, loop, licence, preview path, `used_in`, and the extract command. When no hit scores above 0.5, it says "no fit" and lists the 3 nearest. That list is what a rung-4 hand-key card quotes as its reason.

Example: `clip_search.py "pegasus gallop"` → `m2m/horse/run` (loop), `m2m/horse/trot`, `m2m/bird/flap` (for the wings), `m2m/horse/rear`.

## Rules it enforces
- **Search before you key.** No hand-key card (rung 4) without a pasted `clip_search` result showing no fit.
- **The named tool.** When you name a library, the search is limited to it first.
- **Banned stays banned.** Mixamo, Motion2MixamoRig and prompt2rig files are never listed. A hash match on import fails `clip_extract`.
- **One copy.** `used_in` shows when a clip already sits in another game's asset library, so we stop downloading it again.

## Acceptance tests
1. `"horse walk"` → `m2m/horse/walk` first.
2. `"skim a stone"` → a throw clip in the top 3.
3. `"pegasus"` → horse rig first, bird flap in the list.
4. A Mixamo file from `D:\3DApps\MixamoLibrary` → refused by hash.
5. `clip_extract` writes the GLB and a manifest line naming CC0 and Mesh2Motion.

## Build estimate (30-min steps)
| Step | What | Steps |
|---|---|---|
| 1 | `build_catalog.py`: asar + GLB readers, the UAL and UE template scan, the asset-library scan, sha1 | 2 |
| 2 | Species and synonym tables, FTS5 + fuzzy ranking, `clip_search.py` | 2 |
| 3 | `clip_extract.py` + manifest/CREDITS writer, the Mixamo hash refusal | 1.5 |
| 4 | Acceptance tests, playbook and skill lines | 1 |
| | **Total** | **6.5 steps ≈ 3.25 h** [estimate] |
