---
name: nav-check
description: "Bots and enemies walking: stuck, bunched up, lost, and ways out of the map. Load before writing how they move and after any layout change."
---

# Nav check (Unity): everyone can get where they should, and nobody gets out

**Read first:** `D:/UnrealProjects/.claude/skills/nav-check/SKILL.md`: reading the faults, how bots should walk by what the game needs, rules for every walking bot, borders. Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.
For NavMesh set-up load `unity:initialize-ai-navigation`.

## The tool
```
python D:/UnityProjects/_tools/world_check/world_check.py nav <Project> --scene Level1 --jump 1.2
```
Writes `<Project>/Logs/world_check/nav_map.jpg` (look at it) and `nav_report.md` (places in Unity metres). Exit 0 clean, 1 faults, 2 not measured (never report 2 as clean).
**The project must be closed in the Unity Editor.** It queues by itself, plays the scene without a window and takes its own files out again.

| Need | Option |
|---|---|
| The player can jump | `--jump <height in m>` and `--speed <m/s>`: Unity has no standard place to read them from |
| Player not tagged `Player` | `--player ObjectName` |
| Bots without a NavMeshAgent | `--bots ComponentName` (then STUCK can't be judged) |
| The scene opens on a title | `--start Namespace.Class.Method`: a static method without parameters that starts play |
| Hunting bots | `--rabbit 6`: the player is put somewhere far every 6 s |
| Many bots | `--copies 20` |
| The game ends a fall | `--killy -20` |
| Players belong in one part only | an object named `NavZone` with a box collider (trigger), or `--zone x0,z0,x1,z1` |
| Judge again without playing | `--judge` |

Options are remembered in `<Project>/Docs/world_check.json`; faults that are meant to be there go in it under `"intended"` with a reason.
`both` instead of `nav` also runs the ground check, in one Unity start.

**How it looks:** the player's own capsule (CharacterController, or its collider) is moved through the real colliders. NavMeshAgents are followed on the NavMesh, links included. Not seen: ladders, dashes, double jumps, swimming, moving platforms; doors count as they stood at the start; only the first agent type is mapped.

## Unity faults to look for first
- **"Not on the NavMesh"** in the report: the agent stands over a hole, too high, or its agent type has no baked surface. It never moves and only logs a warning.
- **Player and NavMesh disagree:** a bot walks through a prop that has a collider but wasn't in the bake, or stops at one that has none. NavMeshSurface: Use Geometry = Physics Colliders, right layers, bake again after every layout change.
- **Agent size:** radius and height of the agent **type** (bake) equal the bot's collider. The Agent component's own radius only sets avoidance.
- **Agent and Rigidbody or CharacterController on one bot** fight each other: Rigidbody kinematic, or `updatePosition = false` and move the body yourself.
- **Doors and crates that move:** NavMeshObstacle with Carve, "Carve Only Stationary" on.
- **Avoidance:** every agent at priority 50 blocks the others in a doorway: spread it (30 to 70). `stoppingDistance` at least radius + 0.2 m.
- **Path set every frame:** `SetDestination` only when the target moved over 1 m, spread over frames. Check `pathStatus`: `PathPartial` means it can't get there, so pick another goal.
- **Teleport** an agent with `Warp`, never `transform.position`.

## Full description (for search)
Load before writing or changing how enemies, bots, guards, crowds, animals or companions walk, chase, patrol, surround, avoid each other or spawn in a 3D Unity game, and after any level layout change. Also when bots get stuck, bunch up, walk in circles, don't move at all or leave the map, or when the player can fall out of, climb out of or get trapped in the level. One command plays the scene hidden, finds every place the player and the bots can reach, records where bots really walk, and gives a map from above plus a fault list, worst first.
