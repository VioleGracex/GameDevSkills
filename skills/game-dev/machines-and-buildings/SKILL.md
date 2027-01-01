---
name: machines-and-buildings
description: "Robots, machines, buildings and stairs: joints, pistons, gears and tracks that never look disconnected; what is one mesh, which wall runs longer, no flicker at joins. Load before modelling or rigging any of them."
---

# Machines, robots, buildings and stairs

**Read `_reference/rules/MACHINES_AND_BUILDINGS.md` in full first** (a copy is in `references/rules.md`). Pictures of right and wrong: `references/Machines_and_Buildings_Guide.pdf`.

## The two rules
1. **Machines: metal does not bend.** Every hard part is stiff, turns about a real pin, and still touches its neighbour in every pose.
2. **Buildings: cross or bury, never share a face.** At each join one part runs on and the other stops against it.

## Machines: order of work
1. List every moving part: what it turns about, which joint type, smallest and largest angle, what drives it.
2. Model the joint first (fork and tongue, plate, cup, sleeve), then the shape around it. Round ends share the pin's centre.
3. One bone per hard part, on the pin's centre, weight 1. Pistons: two bones that aim at each other.
4. Write `joints.json` and run the check:
   ```
   python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- "D:/steam/steamapps/common/Blender/blender.exe" -b --factory-startup -P D:/UnrealProjects/.claude/skills/machines-and-buildings/scripts/machine_check.py -- <model.blend|fbx|glb> --joints joints.json
   ```
   ```json
   {"joints": {"forearm": {"axis": "X", "min": -10, "max": 120}}, "pistons": [["sleeve_bone", "rod_bone"]], "soft": ["hose_01"], "touch": [["fender", "wheel"]]}
   ```
   `axis` is the bone's own axis. `touch` lists parts that may meet although neither hangs on the other. Fix every `GAP`, `CLASH`, `ROD-OUT` and `SOFT`, never the list. After changing the script run it with `--selftest`.
5. The check does not see: a pivot slightly off centre, a small part completely inside a larger one, clearances under 1% of the machine (`--gap`), parts moved by game code. Look from four sides at the smallest, middle and largest angle, then at 12 frames in the game.

Armour or a robot shape on a human skeleton: `human-anatomy` too.

## Buildings and stairs: order of work
1. Decide one mesh or separate parts (table 2 in the rules). A flight of stairs is one mesh; railing and doors are separate.
2. At each corner, floor, roof, sill and step, name the part that runs on (table 3). Can't name it: the join is not designed yet.
3. Stairs: number of steps = storey height / 17.5 cm, rounded; build one less, because the upper floor is the last step. Add the ramp collision.
4. Run `_tools/zfight/zfight_check.py` (`depth-fighting` skill), then look at the joins from close by with a moving camera.
5. Do the doors, stairs and rooms make sense, and can people reach them: `world-logic`. Repeated groups are saved `BP_` Blueprints (`SAVED_MAPS.md`).

## Full description (for search)
Robots, machines, buildings, stairs.
