# Saved maps: every level is a real map you can open and edit (person's rule, 27 Dec)

"make sure all new projects scenes levels maps are saved as blueprints umaps not made of code". Applies to every new project, for every still scene: levels, arenas, boards, menu and title scenes, cut-scene sets, lobby. The six contract games keep how they were made.

1. **Every scene is a saved `.umap`** in `Content/<PREFIX>/Maps/`, with its ground, buildings, props, lights, fog, post process, start points, camera spots and blockers inside it as separate actors that can be clicked and moved. An empty map that a GameMode or a "World" actor fills when play begins is a fail, also behind a loading screen.
2. **Every group of pieces used more than once is a saved Blueprint** `BP_<Thing>` in `Content/<PREFIX>/Prefabs/` (a lamp with its light, a stall with its goods, a door with its frame). Maps place the Blueprint, so one edit changes every copy. A single prop stays a plain mesh.
3. **Things the game moves** (enemies, doors, lifts, pick-ups, traps) are C++ classes with a saved Blueprint child that holds the mesh, sizes and settings. Those that belong to a place are put in the map; those that arrive during play come from their Blueprint.
4. **Rules stay in C++:** scoring, AI, input, saving. A prefab Blueprint holds parts and settings, not game rules.
5. **Code may spawn** only what the rules create, move or score: enemies, projectiles, effects, debris, pick-ups, pooled items. Mark such a line `// MAP-OK: <why>`.
6. **Random levels** (a maze, dungeon rooms): each room or tile is a saved Blueprint or small saved map; code only picks and places them. At least one finished layout is also saved as a map, so it can be looked at and edited.
7. **Materials are saved assets** (material instances), never made while running for still scenery.
8. **A script may build a map the first time** (editor Python: place the actors, save the map). From then on the saved map is the master: scripts change named actors only, and never rebuild or overwrite a saved map unless run with `--force`, after a copy of the map is made. Hand edits by the person are never lost.
9. **Placement code reads the map:** gameplay finds places by actor tags or typed marker actors (spawn point, route, camera spot), never by coordinates typed in C++.

## Check
`python _tools/map_assets_check.py <Game>` (seconds, Unreal not needed) must end in `SAVED MAPS: OK`. It fails on an empty map, a default map that isn't the game's own, and C++ that places meshes, lights or fog. The v1 gate runs it as item WD-13 (`v1_gate.py <Game> run maps`).
Then open each map in an off-screen editor picture and see the whole scene there **before** pressing Play. The check can't see that.
