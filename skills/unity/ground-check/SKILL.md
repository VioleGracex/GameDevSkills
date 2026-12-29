---
name: ground-check
description: "Props planted in the ground: floating, sunk, tilted or clipping plants, poles, rocks, stalls; dropped weapons and corpses. Load before placing props or writing drop and death code."
---

# Ground check (Unity): planted, not placed, and nothing loose clips

**Read first:** `D:/UnrealProjects/.claude/skills/ground-check/SKILL.md`: planting rules per kind, what the eye checks, verdicts, common mistakes, loose things and bodies. The numbers there are cm (100 = 1 Unity unit). Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.

## The tool
```
python D:/UnityProjects/_tools/world_check/world_check.py ground <Project> --scene Level1 --shots 8
```
Writes `<Project>/Logs/world_check/`: `Level1.md` (worst first, with the fix, places in Unity metres), `Level1_map.jpg` (from above), `Level1_shots.jpg` (close, low camera). Exit 0 clean, 1 faults, 2 not measured.
- **The project must be closed in the Unity Editor.** It queues by itself, starts Unity without a window and never saves the scene.
- It measures the **visible meshes**, so props without a collider are checked too. A model or prefab with several parts counts as one object.
- `--kinds my.json` for the game's own names: `[["pole", "gnomon|beacon"], ["rock", "shale"]]`. Kinds: flat, plant, tree, pole, rock, stand.
- **Not seen:** trees and grass painted on a Terrain (Unity plants those), skinned characters, and everything spawned at run time. Check those in the Game view.
- Look at the pictures before calling a mark a fault: leaves over a stone or a tent deck set in sand can be fine.

## Fix the rule that placed them
Scatter code traces down from **several points round the real base** (`Physics.Raycast` against the ground layer only), then lowers to the lowest hit plus the depth in the table. Resting things: `transform.up` from the ground normal. Place in the Editor and save it in the scene or prefab, never at run time.

## Loose things (no one holds them any more)
There is no Unity kit: do it by these rules, then provoke the ten situations in the shared skill.
- **Let go in the frame the fingers open:** `SetParent(null, true)`, collider on, `isKinematic = false`, give it the hand's velocity, Interpolate on, Collision Detection **Continuous Dynamic**.
- **Clear the wall first:** if it was held into something, push it out with `Physics.ComputePenetration` before physics starts, or it shoots away.
- **Colliders:** Box, Capsule or **convex** mesh; a long weapon gets 2 or 3. A concave mesh collider can't move with physics.
- **The holder's own body:** `Physics.IgnoreCollision` with it for about 0.3 s, then on again, so the item rests on the corpse.
- **What stands on a breaking table:** find it with `Physics.OverlapBox` above the top **before** the table goes, wake it (`WakeUp`) and let it fall. A sleeping Rigidbody stays in the air when its support is disabled.
- **Ragdolls:** joint limits set, Enable Projection on, no overlapping capsules, body parts on a layer that hits the world.
- **It leaves with a cause:** picked up, sinks or dissolves with the body; pooled and capped, oldest out of view first.

## Full description (for search)
Load before placing, scattering or judging plants, trees, poles, lamps, fences, rocks, barrels, stalls, statues, rugs or path tiles in a 3D Unity scene, and before any code where a character dies, drops or loses a weapon, or something that holds things breaks, moves or disappears. Also whenever something clips, floats, stands on one edge, sinks or stands inside another prop. One command measures the real base of every placed object against the ground under it, draws a map from above, lists the worst first and photographs them close up. For 2D levels use world-logic-2d.
