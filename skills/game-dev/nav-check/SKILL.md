---
name: nav-check
description: "Bots and enemies walking: stuck, bunched up, lost, and ways out of the map. Load before writing how they move and after any layout change."
---

# Nav check: everyone can get where they should, and nobody gets out

For enemy fights (attack range, slots, hits) also `_reference/rules/MOTION_AND_CONTACT.md`; for where bots appear `_reference/rules/SPAWNING.md`; for engine calls (NavMesh, AIController, Behavior Tree) the `ue-ai-navigation` skill.

## Quick start
```
python D:/UnrealProjects/_tools/nav_check/nav_check.py <Game>
```
Writes `<Game>/_work/nav_check/nav_map.jpg` (look at it) and `nav_report.md`. Exit 0 clean, 1 faults, 2 not measured (never report 2 as clean).
It works in 5.8 and 5.9 games, with or without a NavMesh, and with levels built by code, because it moves the player's and the bot's **real capsule** through the **real collision** of the running game. Nothing is added to the game. It queues through `heavy_lock.py` by itself and waits while that game is being built.

| Need | Option |
|---|---|
| The game opens on a title or story card | `--keys "Enter@2+SpaceBar@4"` (key @ second), or the game's own start flag in `--args "-MyFlag"` |
| The game has no jump button | `--nojump`. Unreal characters have a jump speed even when no key jumps; without this, rails he can never climb come up as LEAVES (PriceOnYourHead, 28 Dec) |
| Bots that hunt the player | `--rabbit 6`: every 6 s the player is put at a far spot bots should be able to reach, so the hunt crosses the whole level |
| Many bots at once | `--bots 20`: 20 copies of the first bot. If the game mode must set bots up itself, use the game's own spawner or wave flag |
| Bots that are not Characters | `--class PartOfClassName` |
| Players belong only in one part | tag any box actor `NavZone`, or `--zone x0,y0,x1,y1` |
| Another map, longer watch | `--map L_Name`, `--secs 120` |
| Judge again without starting the game | `--judge` |

The options are remembered in `<Game>/Docs/nav_check.json`. A fault that is part of the game (a cliff that ends the run) goes in the same file under `"intended"` with the reason; never leave a real one there.

## Reading the result
| Fault | Means |
|---|---|
| LEAVES | the player can fall out of the level or walk away from it for ever |
| OUTSIDE | the player can stand outside the level zone |
| TRAP | the player can get in but never out: a soft lock |
| CUT OFF | a bot starts where it cannot walk to the player's start |
| FELL OUT | a bot went below the level |
| STUCK | a bot wanted to move for 2 s and stayed on the spot, away from the player |
| JITTER | a bot turned back and forth on the spot for 3 s |
| CIRCLES | a bot walked 8 m in 10 s and got nowhere, away from the player |
| INSIDE EACH OTHER | two bots in the same place for 1 s |

Below the table, **decide by the game's need** (table below): spread, bots that never moved, bots all on one path, safe spots no bot can reach, passages too narrow for two.

**Not seen by the tool:** ladders, climbing, dashes, double jumps, swimming, flying; doors and lifts are judged as they stood at the start; bots spawned after the start are watched while they walk, but their spawn point is not tested for CUT OFF. For those, test in play.

## How bots should walk, by what the game needs
| Kind | Right when | How |
|---|---|---|
| Hunting horde | they come from several sides, spread over 60% or more with `--rabbit` | each bot gets its own place on a ring round the player; half take the second-best way; far bots think less often |
| Guards | each covers its own post or route; low spread is right | route points on reachable ground, a stop and a look at each, a way back to the post after a chase |
| Crowd, civilians | every open area has someone, nobody walks in step | pick the least visited of 5 random reachable points; pause 1 to 6 s; walk speeds differ by 10 to 15% within the clip's range (`MOTION_AND_CONTACT.md` 1b) |
| Squad or companion | beside or ahead of the hero, never in the doorway | fixed places round the leader; give way when the hero walks at them; out of sight and far behind: catch up unseen |
| Arena or boss | no spot is safe, no bot leaves the ring | ring edge blocks bodies; blue area on the map has an answer (a throw, a leap) |
| Racers, runners | all lanes used | a path line plus each racer's own side offset; overtake by changing the offset |

## Steering, from cheap to big: take the first that does the job
1. **One open room, up to about 10 bots:** walk straight at the target; if a sweep ahead (0.5 to 1 s of walking) hits a wall, take the freest of 5 to 7 directions; add a push away from bots closer than 2 to 3 radii.
2. **Rooms, corners, several floors:** NavMesh with `AAIController::MoveTo`. Agent radius and height in the project settings equal to the bot's capsule. A level built by code needs runtime generation (`Dynamic`) and one build after everything is placed. No bounds volume means every move fails without a message.
3. **Bots meeting each other:** `UCrowdFollowingComponent` (Detour crowd) on NavMesh bots, **or** RVO on the movement component, never both on one bot: they pull against each other. Detour handles 50 bots by default and each looks at 6 neighbours (`MaxAgents`, `MaxAvoidedAgents` in `[/Script/AIModule.CrowdManager]`): raise `MaxAgents` for more.
4. **Hundreds:** Mass (`ue-mass-entity`), only if the idea needs it.

## Rules for every walking bot
- **Goal on reachable ground:** project it to the floor or NavMesh first. If it can't be reached, go to the nearest place that can and do something sensible there; never run against the wall.
- **Arrive, then stop:** arrival distance is at least the capsule radius plus 20 cm, and leaving needs 1.5 times that, so it doesn't start and stop.
- **Keep a choice at least 0.5 s.** New path only when the target moved over 1 m or the path broke. Spread the thinking over frames; never all bots on one frame.
- **Stuck rescue in steps:** moved under 30 cm in 1 s while wanting to → new path → side step to the freer side → another goal → after 6 s, and only out of the player's sight, move to the last good floor. Count each in the log: `NAV rescue <bot> <step> <place>`. A place that shows up often is a level fault: fix the level, not the bot.
- **Body and clip agree:** the bot turns toward where it walks, starts and stops with the clip, and plays idle when blocked. Walking in place at a wall is the fault viewers see first.
- **Doors and narrow places:** walk ways at least 4 radii wide where bots meet, or one waits outside for the other. No prop stands within 2 radii of a door.
- **Small props on the route** either block fully with a simple shape or not at all; a low lip catches capsules. Step height covers every kerb and stair.
- **A cap on how many come at once** (2 to 4 near the hero, the rest wait and move at a distance), so nobody stands inside anybody.

## Nobody leaves the level
- **A border at every edge the player can reach,** and a visible reason for it: wall, rail, cliff, water, thick plants. Its blocker goes higher than the jump from the highest thing standing near it, and has no gap wider than a capsule. Both players and bots are blocked by it (check the collision channel).
- **No way out over props:** crate next to a wall, slope beside a rail, roof reached by a jump. The map shows it as LEAVES or OUTSIDE.
- **Falling has an answer:** kill height set a little below the lowest floor; the player comes back at the last safe ground in under 2 s or the run ends clearly; a bot goes back to its pool.
- **Every pit has a way out** or ends the run at once.
- **Spawns, pick-ups and goals** stand on ground the player can reach and leave again.
- **Knock-back, dashes and leaps** use a swept move, so they stop at the border too; test them at every border by hand.

## Steps
1. New level or new bots: name the kind of walking (table above) in the README or design brief, one line each.
2. Run the check once the grey box stands, again after each layout or AI change, and before handing over.
3. Look at the map: is every room grey or green, is every floor there, does the player start in the right place? A missing room means a blocked door or a way the tool can't walk (ladder): say which.
4. Fix from the top of the list. Fix the level before the bot code when several bots fail in one place.
5. Run again until exit 0, then play the bots once in the game: the tool sees where they are, not how they look.
6. Report: faults before and after, spread, what the tool could not see.

## Common mistakes
- **Clean but no bots seen:** the game was still on its title. The report says so; add `--keys` or `--args`.
- **Turning collision off** so a bot stops being stuck: then it walks through things. Move the prop or the route.
- **Teleporting stuck bots in view.** Only out of sight.
- **Same target point for every bot:** they arrive as one lump. Give each its own place.
- **An invisible wall in the open:** put something there that explains it.

## The tool itself
`_tools/nav_check/`: `nav_check.py` (run and judge), `NavCheck/` (recorder source), `build_plugin.py 5.8|5.9` (needed after an engine update), `nav_check.py SELFTEST 5.9` (a small level with known answers: run it after any change to the tool).

## Full description (for search)
Load when the person types /nav-check, or before writing or changing how enemies, bots, guards, crowds, animals or companions walk, chase, patrol, surround, avoid each other or spawn in any Unreal game in this folder, and after any level layout change. Also when bots get stuck, bunch up, walk in circles, stay in one corner, walk into walls, stand inside each other or leave the map, or when the player can fall out of, climb out of or get trapped in the level. One command runs the game hidden, finds every place the player and the bots can reach, records where bots really walk, and gives a map from above plus a fault list, worst first.
