# Top mistakes across 13 games (read before every new game)

Built 2026-12-05 from the `_prompts/` (the person's fix lists and moderator feedback) and `Docs/coordination/tasks.json` of:
- **Finished** (`G:\Finished_Unreal_Projects`): BarrowSun, ChoirOfTeeth, ExorcistsCut, FeatherDaedalusKept, FrostOnTheAllotment, GrannyHatchback, LongbowAtTheBreach, SeedForTheSun, SocksAndSuspects, SphinxTapsTwice, WyrmDerby.
- **Archived** (`F:\UnrealArchive`): SedanCharge, TideInHerMirror.

Ranked by how many games were hit × hours lost. Short names in the tables: Barrow, Choir, Exorcist, Feather, Frost, Granny, Longbow, Seed, Socks, Sphinx, Wyrm, Sedan, Tide.

Each mistake has a check that can fail. Use the kickoff report of a new game to name the 10 that threaten it most, and the check you will run against each.
Style bars live in [QUALITY_STANDARDS.md](QUALITY_STANDARDS.md); the detail per game lives in [LESSONS_ACROSS_GAMES.md](LESSONS_ACROSS_GAMES.md).

## The five that cost the most
1. **Hands on held items.** About 3,500 min across 8 games. Worst cards: Tide T-15 600 min, Sedan T-90 460, Sphinx T-83 374, Sphinx T-101 290.
2. **Things passing through things.** All 13 games.
3. **"Empty / bland / low asset quality" world.** The moderator's most frequent words.
4. **Hero or models not matching the reference.** Remade 2 to 4 times in 7 games.
5. **One fault iterated card after card.** Examples: the BarrowSun sea (about 25 cards), the WyrmDerby rings (6 cards) and camera (5 cards), the LongbowAtTheBreach arrows (6 cards).

## Table
| # | Mistake | Games | Source (examples) | Check that catches it | Prevention |
|---|---|---|---|---|---|
| 1 | Hands clip or float on held items; wrists broken or twisted; fingers not wrapped | Barrow, Exorcist, Frost, Granny, Longbow, Sphinx, Sedan, Tide | Sedan T-90; Tide T-15/T-37; Sphinx P/grip_fingers_depth.txt; Granny P/1121_2026_refinement.md | Side and play-camera close-up per grip; wrist-to-grip miss over 10 mm fails; `twist_check.py` TWIST-OK | CLAUDE.md Animation + hands; `fp-hand-posing` skill; build the grip **before** gameplay; prop pivot at grip |
| 2 | Bodies, props, throws or arrows pass through walls and each other; no collider | all 13 | Socks P/13 ("never in any game"); Feather P/_1335_clipping_quality.md; Longbow T-99; Exorcist F-31 | Walk-into test; collider sized from measured bounds; `QA-VIOLATION prop-overlap` | CLAUDE.md Movement and collision |
| 3 | Floating or sunk objects: props, lamps, coins, corpses, wheels, taps | Barrow, Choir, Exorcist, Feather, Frost, Granny, Longbow, Socks, Tide | Feather T56/T129; Longbow T-11/T-33; Granny T-51; Choir F-2 | Trace-down placement; every prop has support; one frame per room | Placement code only, never hand nudges |
| 4 | World empty or bland; void or flat plain past the play area; the far field unfinished | Barrow, Exorcist, Feather, Frost, Granny, Seed, Socks, Sphinx, Wyrm, Sedan | Exorcist P/moderator_v2 + v3; Granny P/feedback_2026-11-22_moderator.txt; Wyrm P/2026-11-26_moderator_round4.md | Views in 8 directions: foreground, mid and far layers in every one; nothing reads as filler | QUALITY_STANDARDS Environment bars; dress the ending from day 1 |
| 5 | Primitive or placeholder look: spheres, "clay", slabs, boxes, cones, flat 2D trees or painted walls, simple-shape VFX | Socks, Sphinx, Seed, Feather, Frost, Granny, Exorcist, Wyrm, Sedan, Longbow | Socks P/16 (ferret "many spheres"); Sphinx T-64; Sedan P/12-02; Frost R7/R8 | Silhouette and close-up review vs the shipped benchmark; any primitive read fails | CLAUDE.md 3D asset quality; [CHARACTER_SCULPT_TECHNIQUE.md](CHARACTER_SCULPT_TECHNIQUE.md) |
| 6 | UI generic or boxy, too big, thin buttons, text past its border, cards overlapping | Barrow, Choir, Exorcist, Feather, Frost, Granny, Seed, Socks, Sphinx, Wyrm, Sedan, Longbow | Wyrm P/round1 + round3; Frost P/ui2_skills_hints.txt; Sedan P/12-02 | Busy-frame screenshot with the zone map; zoom on every rim | CLAUDE.md UI + framed-art laws; one world-themed kit first |
| 7 | Flicker: shadows, TSR smear, flush faces, full-screen FX, sea popping | Barrow, Choir, Exorcist, Feather, Granny, Longbow, Socks, Sphinx, Wyrm, Tide | Granny T-14 (140 min); Sphinx T-96; Wyrm W-176..182 | `zfight_check.py`; flicker scan of one walk past each wall | `depth-fighting` skill |
| 8 | Static hum or endless loops; generic, funny or harsh sounds | Barrow, Choir, Feather, Granny, Wyrm, Exorcist, Tide, Longbow, Sphinx | Barrow FB-40 (pure sine); Granny T-33; Exorcist P/04_black_scope.md | List every loop playing at the win and at a restart; no noise-based loop; one-shots never use loop assets | [LESSONS_ACROSS_GAMES.md](LESSONS_ACROSS_GAMES.md) Sound |
| 9 | Too simple, too easy or boring; "complexity needs to improve" | Barrow, Choir, Exorcist, Feather, Frost, Sphinx, Wyrm, Seed, Socks, Longbow | Feather P/2026-11-19_moderator_changes_requested.md; Frost round2; Sphinx P/redesign_skills.md | README rules table shows 3 to 4 sections that each add a new idea, plus real danger | CLAUDE.md Depth; new obstacle types per section, not more of the same |
| 10 | Camera clips walls, sticks, zooms or bounces; wrong vantage or scale; too much shake | Socks, Wyrm, Granny, Choir, Exorcist, Longbow, Sedan, Tide, Seed | Socks P/29/30/38/39; Wyrm W-167..170; Granny P/2026-11-22_camera_underground.txt | Drive the camera past every wall, pole and corner; no clip, no jump over 1 frame | CLAUDE.md Camera; tune it once with the person, then freeze the values |
| 11 | Textures repeat, are noisy or fuzzy, or look plastic-smooth; puddles look painted | Seed, Longbow, Choir, Exorcist, Socks, Granny, Sedan, Frost, Sphinx | Seed P/2026-11-21_feedback1.md; Longbow T-4i; Sedan T-84 | Ground at 3 distances: no visible tile repeat under 8 m; roughness varies | Macro variation + detail blend; ambientCG/Poly Haven 2K |
| 12 | Hero or models not like the reference; remade several times | Seed, Socks, Frost, Wyrm, Sedan, Tide, Granny | Seed P/feedback1; Wyrm W-12; Frost C-3..R-3; Sedan T-139 | Side-by-side with the reference at the same angle before any rig | Turnaround first; 3 rounds, then rebuild |
| 13 | Exposure wrong: night too dark, blown-out white, purple cast | Longbow, Sphinx, Socks, Sedan, Exorcist, Barrow, Tide | Sphinx T-86; Longbow T-12/T-48; Barrow P/playtest2 (1:49) | Near-black under 15%; no clipped white on the ground | Fixed EV100 and physical light values from frame 1 |
| 14 | Characters glide, slide or move jerkily; legs don't match distance | Longbow, Socks, Frost, Tide, Wyrm, Barrow | Longbow T-8/T-80/T-82; Frost round2 + r3 | Foot slide under 2 cm over a 12-frame strip | Stride tied to speed; AnimCrossfade |
| 15 | Controls wrong: reversed, double-click, a key that does nothing, sluggish mouse, stuck after alt-tab | Feather, Granny, Socks, Longbow, Frost, Sphinx | Feather T1/T74; Granny T-15 (110 min); Longbow T-4f | Real-input check of every control | CLAUDE.md Controls (test like a player) |
| 16 | Player can't read what to do: target, move range, turn order, hold notes, pickups | Exorcist, Seed, Socks, Choir, Tide, Barrow | Exorcist F-3/F-21; Seed feedback1; Socks P/33 | A first-time viewer names the goal and the next action from one frame | Glow or outline on usables; one-line hint per new idea |
| 17 | One fault fixed one card at a time, flip-flopping or reverted | Barrow, Wyrm, Longbow, Sphinx, Sedan | Barrow FB-65..91; Wyrm W-167..170, W-176..182 | Third card on the same thing means stop and find the cause | Fix the cause, not the instance; never flip a value twice |
| 18 | "Built, not checked in game" handed over | Longbow, Sphinx, Sedan, Wyrm, Feather, Barrow | Feather T53..T118; Longbow T-70..T-111 | One real game frame per visual card before Done | CLAUDE.md Hand over complete work |
| 19 | Restart or ending broken: leftover FX, frozen hero, weak ending, engine text on screen | Barrow, Frost, Granny, Tide, Sedan, Socks | Barrow FB-83; Frost ("Preparing Textures (1)"); Tide P/feedback_2026-12-01.txt | Shoot 1 s after restart and the last 5 s of the ending | CLAUDE.md Restarting levels; hold Play until shaders compile |
| 20 | Material failed to compile: grey grid, black foliage, WorldGridMaterial slots | Barrow, Sphinx, Exorcist, Wyrm | Sphinx T-102; Barrow FB-51; Exorcist F-9 | grep `Failed to compile` plus one frame after every import | CLAUDE.md Traps |
| 21 | Effects too simple or wrong: full-screen darken, blocky smoke, arrows as VFX | Sphinx, Frost, Longbow, Socks | Sphinx T-96; Frost R7/R8; Longbow T-4m | Each effect has a visible cause and never fills the screen | `ue-niagara-effects` skill |
| 22 | Deaths look wrong: corpses sink, walk on or pass through | Longbow, Barrow, Sedan, Exorcist | Longbow T-98/T-102/T-104; Sedan P/11-24 | Death frame from the side: body rests on the floor | Death pose traced to the floor; collision kept |
| 23 | Exhaustive QA, films or autoplay runs nobody asked for | Socks, Exorcist, Barrow, Feather | Socks P/2026-11-17_16 ("dont run QA at all exhaustive"); Exorcist ("dont run autoplay too much") | A card the person didn't ask for gets their OK first | CLAUDE.md No exhaustive QA |
| 24 | Blocked by image generation (BEI timeouts or quota) | Seed, Choir, Feather, Frost, Wyrm | Seed T-1/T-22; Choir N-7/N-16 | One retry, then a scripted or Blender fallback the same hour | Never wait on BEI for a critical-path card |
| 25 | Autoplay bot can't win and eats hours | Feather, Barrow, Exorcist | Feather T144 (230 min) | Bot reaches the win once per merge round | Bot uses the level's own path data, not hand timings |
| 26 | Settings that do nothing, sound too quiet, uneven frames at 60 fps, high power use: found by a friend in the packaged build, not by us | Tide | Tide P/P-1230-003147.md | The checklist in `rules/SETTINGS_OPTIMIZATION.md`, on the packaged build, from the pause menu | [rules/SETTINGS_OPTIMIZATION.md](rules/SETTINGS_OPTIMIZATION.md) |

## What the moderator praised (repeat these)
- **Concept and flow.**
  - ExorcistsCut: "concept ... fantastic, core mechanics solid".
  - BarrowSun: "really like the game".
  - SedanCharge: "Nicely done! The design is nice".
- **Fixed clipping plus better rooms.** SocksAndSuspects: "umbrella no longer goes through the ferret and the rooms look much better".
- **"Easy accept"** for GrannyHatchback, once density, asset quality and clouds were raised. Density and asset quality are the last mile.
