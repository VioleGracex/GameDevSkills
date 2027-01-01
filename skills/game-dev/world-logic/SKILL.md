---
name: world-logic
description: "Level check for 3D: do buildings, stairs, doors, lights and props make sense, and are they reachable and held up? Load before laying out, dressing or judging a level. Fills v1 gate WD-11."
argument-hint: <game or map> [low|default|intense]
---

# World logic v2: nothing is there only because the level needed it

Players notice worlds that look assembled by a level tool. Every structure, prop, source and moving part needs a
reason **inside the premise** of the design brief (`Docs/idea.json` if there is one). Only what the idea names counts: no invented lore.

**Works in every folder.** Paths starting with `.claude/`, `_tools/` or `_reference/` are inside `D:/UnrealProjects`: put that in front when you work elsewhere. For a game outside that folder, or not made in Unreal: skip the gate (section 6) and the ground-check tool, judge 4b by eye from frames, take the premise from the game's own design docs, write the table to `<Game>/Docs/world_logic.md`, and say in the report what was skipped.

## Modes (pick one; say which in the report)
| Mode | When | What you do |
|---|---|---|
| **low** | one fix, one new prop, a quick look | Seven questions on the changed pieces only, 1 frame each. No table update, no gate run. |
| **default** | level milestone M2, any layout change, first playable | Premise rules + one table row per structure kind, 1 frame per row, gate run. |
| **intense** | before a finished build, or after feedback on the world | Default, plus every section walked at play height and from above, background and horizon, the shot-list moments, 2 seeds for generated layouts, and every feedback point re-checked at its moment. |

## 1. Premise rules (default, intense)
Top of `Docs/v1/world_logic.md`: `Mode: <mode>` then `## Premise rules`, 3 to 8 lines: what is natural and built, and by
whom; era, technology and materials; which impossible things exist (only those the idea names); climate and condition.

## 1b. Several worlds in one game (party games, hubs, level select, one theme per map)
When a game has maps with different themes (a board plus minigame arenas, a hub plus themed levels, biomes), **each map + theme is its own world** and gets its own logic. One premise for the whole game is not enough: a sky arena, a tavern and a desert bazaar each have their own builders, materials and climate.
- **Game premise first, 2 to 4 lines:** what is true in every world (magic level, races, era), and **how players get from one world to the next** (portal, teleport dip, travel, a stage set the game names). Arrivals use that same route every time.
- **Then one block per world:** `## World: <map name> (<theme>)`, with its premise rules (3 to 8 lines, as in section 1) and its own section-5 table. Its frames go in `Review/v1/logic/<world>/<kind>.jpg`.
- **No leaking:** a prop, material or creature belongs only to worlds whose premise has it (no snow crystals in the desert, no desert palms on the ice). The same kit reused across worlds is retextured and re-propped for each world's climate and builders.
- **Why this world exists in play:** say who made the place in its premise, and why the players are there. A floating arena needs a stated reason, such as a magic contest ground or a stage the game names. It also needs a visible support: an island, chains or a magic glow under it.
- **Shared edges and skies:** each world gets its own horizon and backdrop. Never the same skybox and the same distant hills behind a tavern and an ice fortress.
- **Interiors** (tavern, vault, library): windows and doors show that world's outside, and every light has a fixture. With an open roof for the camera, the cut edge must look built, with wall plates and rafters stopping at the wall, never sliced geometry. A wall on the camera side is kept low.
- **No `idea.json`** (side projects): the premise comes from the game's design docs and rules texts. Only what they name counts.
- **Work order:** game premise, then one world at a time. A map being rebuilt is judged after its rebuild, by whoever builds it, never from old frames.

## 2. Seven questions for each structure kind
| Question | Fails when |
|---|---|
| Why is it here? | No one in the world uses it; filler; a pillar holding nothing. |
| Who built / uses it? | Wrong scale, era or technology for its users. |
| What holds it up? | Floats, ends in air, rests on nothing, parts detached from their base. |
| How is it reached? | Stairs into walls, rooms with no door, goals the hero's moves can't reach. |
| Is it connected? | Pipe, cable, rope, chain or control with a loose end. Follow every link to both ends. |
| Does it fit? | Clean where it should be worn, wrong style or era, could not survive the climate. |
| Does it behave? | Rain under a roof, light or glow with no source, things appearing from air, a vehicle with no driver sliding instead of floating or rolling, moving parts passing through what rides them, a calm world in front of danger. |

Relations too: routes lead somewhere, wear sits on used routes, doors face routes, containers hold their contents,
lights face what they light, and play edges are made of the place (rails, walls, water), never invisible walls.

## 2b. Built for its people and for the camera (person's rule, 23 Dec)
A place can make sense and still be annoying to play. For columns, posts, trees and statues, ask both:
- **In the world:** does it hold something up, and is this the fewest that would? Would its builders block their own altar, door or path with it? Real shrines leave the approach and the space round the altar open.
- **In play:** with the hero at the altar, chest, lever or door, can the camera turn all the way round without a column hiding the hero? If not, widen the place, move the columns to the far side or corners, or remove some.
Both answers must be yes. Numbers and layouts: `_reference/rules/CAMERA_SPACE_LAYOUT.md` section 2b (gate item WD-12).

## 3. Faults found in our games (check these first)
| Game | Note | Rule it breaks |
|---|---|---|
| ExampleGame | cover block's top floating; backpack glass not attached to its base | held up |
| ExampleGame | gangway stair overlapping the boat as it leaves; boat sliding, no wake | behaves |
| ExampleGame | backpack already on the boat before he brought it | behaves (state matches story) |
| ExampleGame | sprinkler watering concrete, pipe joined to no supply; pumpkin off its stem | connected |
| ExampleGame | "objects placed merely to fill empty spaces"; rooftop needs logical boundaries | why here, edges |
| ExampleGame | wooden blocks and pots floating; flying ropes; platforms set on windows | held up, reached |
| ExampleGame | a rod floating, attached to nothing | held up |
| ExampleGame | red box sticking out of the wall; lamp too low for the room | why here, scale |
| ExampleGame / ExampleGame | empty lot, empty far land, bland streets; cars unlike real ones | fits (busy setting looks busy), scale |
| ExampleGame | item respawning floating higher | held up, arrivals |

## 4. Walk the real level
Free camera in the running game, never code. One frame per row: `Review/v1/logic/<kind>.jpg`, showing the answer
(the support, the entrance, the connection, the source). Judge frames at full size.

**Reach and borders by machine:** `python D:/UnrealProjects/_tools/nav_check/nav_check.py <Game>` maps every place the player and bots can reach, ways out of the level and traps (`nav-check` skill). It does not replace the walk: it can't see ladders, lifts or whether a border makes sense.

## 4b. Planted in the ground (person's rule, 25 Dec; all modes)
Nothing floats, stands on one edge, sinks in, or merely touches: plants grow out of the ground, poles go into it, heavy things press on it.
1. Run `python .claude/skills/ground-check/scripts/ground_check.py <Game> --map <map> --shots 8` for every map (low: only when the change moved props or ground). Rules per kind and fixes: `ground-check` skill.
2. Open `<map>_shots.jpg` at full size. **The numbers only say where to look:** leaves over a stone or a tent deck set in sand can be fine, and a prop with a perfect number can still look pasted on.
3. Fix the placement rule, run again, and write one line per map in `Docs/v1/world_logic.md` (the gate needs it):
   `Ground check: <map> - <N> marks, <M> real, all fixed - <picture path>`
   Props spawned by code at run time are not in the map file: check them in the running game and write `Ground check: runtime - <what was checked> - <frame path>`. Things that lose their holder or their table: `ground-check` skill, last section.

## 4c. Floors and terrain: ground is a thing, not a picture (person's rule, 26 Dec)
"make sure a layer of flesh looks like connected entity not just repeated flat 2d art on floor drawn"
Rejected: a 3 m flesh picture printed over the flagstones of a 280 m hall. The same star of veins came back every 3 m, stone joints cut through the flesh, and it had no thickness, no edge and no source.

**Decide first what kind of ground each layer is:**
| Kind | Examples | How it is made |
|---|---|---|
| **Built** | flagstones, planks, tiles | separate pieces with real gaps and mixed sizes, some cracked, sunken or missing. A pattern may repeat, damage and stains may not |
| **Natural** | sand, snow, soil, grass, rock | real height changes, 2 or 3 materials blended by slope, height and use (paths worn, drifts on the lee side), then stones and plants |
| **Grown or spilled** | flesh, roots, slime, moss, webs, lava, ice, blood | **one connected body, modelled, lying on the ground below.** Never a tiling texture, never printed over the pieces under it |

**Rules for a grown or spilled layer:**
1. **It has a source and a direction.** It comes out of something (a wall mouth, a crack, the monster) as thick trunks that fork, thin out and join up again. Every strand can be followed back to its source.
2. **It has thickness.** Thick near the source (10 to 30 cm where no one runs, under 4 cm on the running line unless it is solid and step-tested), thinning to a wet film. It casts a contact shadow and hides the joints below it; joints show only through the thin edge.
3. **It has an edge.** Uneven tongues, pads and drips climbing over stones and up the wall foot, never a straight cut or a fade to transparent over a whole square.
4. **It leaves gaps.** Bare ground in large, uneven areas shows what it grew over. Cover follows the story: heavy near the source, little far away.
5. **It moves as one** if it is alive: a slow pulse running out from the source, not every patch in step.
6. **The texture is only the skin:** fine grain, wetness and colour. Big shapes (veins, folds, holes) are never in the texture, because those are what the eye sees repeating.
7. **It arrives by growing.** Where it spreads during play, it creeps out from the source along its strands; no cross-fade of the whole floor.

**Rules for every floor and terrain:**
- **No repeat in view.** From the play camera no shape can be found twice. Base texture for grain only; on top, large uneven colour and wetness changes (10 to 40 m), a second texture at another scale and turn, and unique pieces. Modular floor pieces: at least 4 versions, turned or mirrored, never the same two neighbours.
- **Not flat.** Something changes height every few metres: a sunken slab, a rut, a drift, a heap. Keep the running line smooth.
- **Joined to the walls:** dirt, rubble, drift or growth along the foot of every wall and prop, never a clean line.
- **Wear tells the use:** paths, doors and fights leave marks where they happen.
- **Calm where players look for danger:** hazards and players stand out from the floor in colour and brightness; strong detail belongs at the sides.
- The same goes for large walls, cliffs, water and ceilings.

**Check it (every map, before it is called done):**
1. One empty-floor frame from a known camera, 6 to 9 m up and tilted steeply down, covering at least 4 times the texture size. Then:
   `python .claude/skills/world-logic/scripts/tile_check.py <frame> --cam x,y,z,tx,ty,tz,fov --ground <floor z> --out sheet.jpg`
   It finds the patch that best matches itself and draws both boxes. OK under 0.30, LOOK to 0.45, REPEATS above. **REPEATS fails**, except on built floors when the boxes match only in the pattern itself (planks, tiles). `--selftest` checks the checker.
2. One play-camera frame and one at ankle height across the floor. Ask: can I find the same shape twice? Where does this layer come from? Can I see its thickness and edge? Does anything below it show through wrongly?
3. A clean score is not a pass by itself: a flat or badly lit frame also scores low. The eye decides.

## 4d. Realism & physics specification (never say "make it realistic" or "apply real physics")
When building, fixing, or briefing a level, material, water, light, vehicle, or crash in **Unreal, Unity, Blender, or Three.js**, name the exact rendering, shader, or physics technique. Vague requests (*"make it realistic"*, *"better textures"*, *"make it shiny"*, *"apply real physics"*, *"make it beautiful"*, *"8K/photorealistic"*) force the tool or artist to guess. Full wording and worked examples: `D:/UnrealProjects/_share/VisualPromptGuide/the visual picture guide (PDF, not in this kit)` (Chapter 14).

**Real-time rendering & shaders (pick only what the scene needs; check GPU cost):**
| Fault / goal | Technique to specify | Cost / caveat |
|---|---|---|
| Flat, painted surfaces | **Procedural noise** (multi-octave Perlin/fBm) | Very cheap; watch tiling (4c). |
| Smooth stone/wood | **Normal mapping** (cracks, pores in lighting) | Fakes depth; silhouette stays flat. |
| Needs real silhouette bumps | **Parallax occlusion / displacement** | Higher GPU cost than normal maps. |
| Everything shares one shine | **Roughness map** (low = chrome, high = rust/dust) | Always pair with a metallic map. |
| Metal reads as painted plastic | **Metallic map** (1 = bare metal, 0 = rust/wood/cloth) | Almost free in PBR. |
| Stretched UVs on cliffs | **Triplanar mapping** (3-axis projection) | 3× texture reads; great for terrain. |
| Harsh blend between layers | **Vertex paint / height blend** (dirt/moss in cracks) | Cheap; breaks up repetition (4c). |
| Flat gaps and corners | **Ambient occlusion (AO)** (SSAO/GTAO or baked) | Cheap–medium; anchors crevices. |
| Cars/props look floating | **Soft directional shadows** (PCF/PCSS/CSM) | Tune bias to avoid peter-panning. |
| Small props/grass miss shadows | **Contact shadows** (short screen-space) | Low cost; fixes micro-floating (4b). |
| Flags/leaves/skin look like card | **Subsurface scattering (SSS)** | Wrap approx. is cheap; full SSS costs more. |
| Edges blend into background | **Fresnel rim light** (grazing angle) | Very cheap in shaders. |
| Brushed metal looks round | **Anisotropic highlights** (stretched specular) | Built into UE5 / Unity PBR shaders. |
| Calm water needs exact mirror | **Planar reflection** | **Heavy**: re-renders the scene. |
| Cheaper wet-road reflections | **Screen-space reflection (SSR) + probes** | Only reflects on-screen geometry. |
| Pool/shore floor looks dull | **Water caustics** (scrolling net texture) | Cheap as animated texture. |
| Far cliffs look cut out | **Volumetric fog** | **Heavy** at high resolution. |
| Fire/glow looks flat plastic | **Emissive bloom** (HDR intensity > 1.0) | Keep a visible source (section 2). |
| Bright highlights clip white | **ACES filmic tone mapping** | Standard and essentially free. |

**Physics & destruction (start simple; add heavy hero effects last):**
| Fault / goal | Technique to specify | Cost / caveat |
|---|---|---|
| Props/cars pass through walls | **Collision mesh** (simplified convex hull) | Never use raw high-poly mesh for fast rigid bodies. |
| Floaty or slow fall | **Gravity** (-9.81 m/s², often 1.5–2× for snappy feel) | Tune per game feel. |
| Wall/props stay frozen on hit | **Rigid bodies** (topple, rotate, stack) | Sleep distant bodies to save CPU. |
| Wheels spin on ice | **Tire friction** (separate long. / lat. curves) | Lower lateral grip = controllable drift. |
| Car hops rigidly over bumps | **Suspension** (spring + damper per wheel) | Spring = stiffness; damper = wobble control. |
| Balls/tires stop dead | **Restitution** (0 = mud, 0.5–0.7 = rubber, 0.8+ = ball) | Too high causes endless jitter. |
| Hood should dent, not bounce | **Soft body deformation** | CPU-heavy; bake or limit to hero objects. |
| Glass/stone breaks in squares | **Voronoi fracture** (UE5 Chaos / pre-fractured shards) | Pre-fracture offline for real-time speed. |
| Debris spins forever | **Air drag & damping** (linear + angular) | Almost free; settles motion naturally. |
| Defeated body freezes stiff | **Ragdoll / physics asset** | Tight joint limits prevent spaghetti limbs. |
| Boats sink like bricks | **Buoyancy & water drag** (4–6 hull samples) | Cheap and convincing. |
| Capes/flags stay stiff | **Cloth & secondary motion** | Use simple sphere/capsule colliders. |
| Fast projectiles tunnel | **Raycast / sweep test** (continuous collision) | Stops high-speed pass-through. |
| Doors/chains fly apart | **Constraints & joints** (hinge, ball, spring) | Avoid over-constrained loops. |

**Environment layering order (when dressing a scene from scratch):**
1. Shape terrain & sightlines → 2. Vegetation clusters → 3. Near-camera leaf/surface detail → 4. Weathering/wear (moss, scuffs, damp bases) → 5. Moving water/foam → 6. Reflections & ripples → 7. Directional sunlight & shafts → 8. Ambient life (dust motes, birds, wind sway, insects).

## 5. Table (default, intense; the gate reads it)
```markdown
| Structure | Why it exists | Built by / used by | Held up by | Reached by | Fits the setting | Frame | Verdict |
|---|---|---|---|---|---|---|---|
| <kind> | <use> | <makers / users> | <support> | <route> | <material, era, wear> | Review/v1/logic/<kind>.jpg | PASS |
```
One row per kind: each key asset in idea.json, landmarks, doors and gates, stairs, bridges and platforms, light and
effect sources, spawn and arrival points, containers, vehicles and moving parts. No empty or "?" cells.
A FAIL is fixed **in the world** (move, support, connect, give a source, change material, or remove), re-framed and
set to PASS. Fix the placement rule that made it, not one spot.

## 6. Gate
`python _tools/v1_gate.py <Game> run logic` checks the mode line (default or intense), premise rules, every key asset
covered, every cell filled, every verdict PASS, every frame present, and a `Ground check:` line whose picture exists (4b). Milestone M2, item WD-11; re-run after level
changes.

Several worlds (1b): the top `## Premise rules` is the game premise, and each `## World:` block carries its own premise lines and table; every table must pass.

## Patterns reviewers have rejected
| Pattern | Typical fault | Fix that passes |
|---|---|---|
| Filler | props placed only to fill space, with no use or relation to their neighbours | fewer props, each tied to a use and grouped where that use happens |
| Broken systems | a pipe, cable or plant part not joined to its source or target | trace the system end to end and build the missing link |
| Arrivals from nowhere | characters, vehicles or creatures appearing from walls or air, vehicles with no driver | a visible source out of view (door, corridor, gate, horizon) or an arrival effect, and an operator for every machine |
| Wrong containers | contents visible outside or through their container, items lying loose where they would be stored | contents inside until opened; stores, racks or boxes that empty as items are taken |
| Fake boundaries | barriers added only to fence the player, play areas that look like a cut-out island | edges made from the place itself, and enemies that respect edges by behaviour |
| Flat, repeated ground | one texture stamped over the whole floor; flesh, moss or lava printed on stones | section 4c: modelled connected layer with source, thickness and edge; `tile_check.py` |
| Weather and light | rain or snow under a roof, light, glow or shadow with no source | weather only under open sky; every light and glow has a fixture or a cause the idea names |
| Mechanisms | moving parts passing through people on them, inconsistent states (one side open, the other blocked), hazards covering what must keep working, attacks ignoring cover | moving parts check what they carry, states match their use, cover blocks attacks |
| Indifferent world | danger in front of calm bystanders or traffic, empty streets in a busy setting | the world reacts, or the scene is placed where calm makes sense |
| Scale | furniture, vehicles or doors too small or large for their users | real-world sizes for the people who use them, measured, never guessed |
| Hero lost behind columns | a ring of columns, posts or trunks between the camera and the hero at the spot where the hero acts | wider place, open approach side, fewer columns at the corners; soft fade only as the safety net |
| Off-premise objects | structures that could not survive the world's conditions, objects from another era or style | rebuild to the premise's history, climate and technology |

## Common mistakes
- Filling the table from memory or code instead of frames: the gate only checks the table; your eyes check the world.
- Explaining a fault away with invented lore. Only what the idea names counts.
- Checking only what the hero touches. Background pieces are judged too.
- Fixing one spot instead of the placement rule or system that made it: the same fault repeats elsewhere.

**Building walls, stairs or machines:** which piece is one mesh, which side runs longer at a join and how moving parts stay joined is in the `machines-and-buildings` skill.

## Full description (for search)
Load when the person types /world-logic, or before laying out or dressing a level, placing buildings, bridges, stairs, doors, lights, props, spawn points, vehicles or moving parts, and before judging a level, in any 3D game (2D: world-logic-2d). Checks that every structure makes sense inside the idea's premise (why it is there, who uses it, what holds it up, how it is reached, what it connects to, whether it fits and behaves logically, and whether plants, poles and props are properly planted in the ground: runs the ground-check tool). Three modes, low / default / intense. Fills v1 gate item WD-11 (`v1_gate.py <Game> run logic`). Also holds the rules for floors, terrain and grown layers (flesh, moss, lava, snow) and tile_check.py, which finds visible repeats.
