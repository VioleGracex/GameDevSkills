# Spawning: enemies, waves, pickups and anything that appears in play

Person's rule, 13 Dec. Applies to every game, whatever its genre. Read this before writing any code that brings an actor into play after the level has loaded.

## 1. Nothing appears out of thin air
A viewer must always see where a spawned thing came from. Every spawn has a **source** that belongs to the game's world:
- **Source places:** a door, hatch, vent, cave mouth, portal, burrow, pipe, crate, drop ship, the sea, an off-screen road. Characters walk, climb, swim or fly out of it.
- **Visible arrival:** if there is no such place, the spawn plays an arrival that suits the game's style: a warp flash, a dust burst, digging out of the ground, a summoning circle, a drop from above with a landing puff, or a fade-in. The arrival has a sound.
- **Warning first:** a hostile spawn shows its warning 0.5 to 1.5 s before it can act, such as a glow, a crack in the ground or a sound. A player never takes damage from something that appeared less than 0.5 s earlier.
- **Never in front of the player's face:** no spawn inside the camera view closer than about 8 m (scale it to the game), and none inside the player's own space. Prefer points behind cover, off-screen or at a distant source. If a spawn must happen on screen, it uses its source or a full arrival effect.
- **Not on top of anything:** before a spawn, test the spot against bodies, props and walls (the same overlap test as prop placement). If it's blocked, use the next point, or wait. Nothing spawns inside geometry, in the air or under the floor. The spawn point is traced down to the ground.

## 2. Pool everything that comes back
Anything spawned more than a few times in a run comes from a pool: enemies, projectiles, pickups, debris, decals, hit effects, damage numbers.
- **Warm up at load:** create the pool behind the title or loading fade, sized for the busiest moment in the run plus about 25%. No `SpawnActor` in the middle of a fight for pooled kinds.
- **Reset completely on reuse:** health, AI state, timers, animation (back to idle through the cross-fade player), materials and dissolve values, physics (velocity zero, simulation off or on as the kind needs), collision, attached effects and sounds, and the death or ragdoll state. A reused enemy must look and act exactly like a fresh one.
- **Despawn means park:** hide it, switch off collision, tick, AI and sound, and move it out of play. Never `Destroy()` a pooled actor.
- **If the pool runs dry:** wait for a free one, or recycle the oldest one the player can't see. Never grow the pool without limit mid-run, and never steal one the player is looking at.
- **Caps:** set a limit on how many are alive at once for each kind, and on the total of everything. The busiest moment has to hold the game's frame rate (60 fps target).

## 3. Fit the genre
Choose the source, warning and pacing that suit the game, and write the choice in the README.

| Kind of game | Where things come from | Warning and pacing |
|---|---|---|
| Wave or tower defence | Fixed lanes, gates or an off-map road; wave preview | A wave timer or horn; staggered arrivals, never a whole wave in one frame |
| Shooter, action, stealth | Doors, vents, patrol routes, reinforcements from a vehicle | Shouts or sounds before contact; no spawns behind the player in a cleared room |
| Survival or horde | Dark edges, burrows, the fog line, out of sight | Steady trickle; a cap on how many can be close at once |
| Platformer or runner | Pipes, nests, off-screen ahead; reset when the section reloads | Readable pattern, placed for the jump, never landing on the player |
| Boss or arena | An entrance cinematic, arena gates, summoning by the boss | The boss is seen arriving; adds come from a visible source |
| Sea, air or space | The horizon, clouds, a warp gate, under the water | Wake, contrail or warp effect; a marker at the screen edge |
| Puzzle or cozy | Delivery chutes, doors, characters walking in | Gentle; no surprise spawns |

## 4. Checks
- The game logs `QA-VIOLATION spawn-in-view <kind> <distance>` for a spawn in view closer than the limit without a source or arrival effect.
- It logs `QA-VIOLATION spawn-blocked <kind>` for a spawn inside a body or geometry.
- It logs `QA-VIOLATION pool-alloc <kind>` for `SpawnActor` of a pooled kind after play has started.
- One focused check per game: free-camera stills of a few spawns from the play camera (the source or arrival effect is visible), and the busiest moment holding its frame rate.

## Hazards: where they come from and where they go (person, 18 Dec)
- **Source:** every spawned hazard (barrel, rock, car, fireball, log) comes out of something built in the level that would really make it: a chute, cliff edge, gate, cannon, pipe. The source is modelled and visible, and warns before each one.
- **End:** plan the end of its path together with the source. It breaks against a wall or stop, drops into a pit, sinks, burns out, or leaves through a gate or tunnel. Breaking gives debris, an effect and a sound that fit the material.
- **Never:** vanish or fade in view, stop dead in the open, pile up, or be removed by a timer while the player can see it. Return it to the pool only once it is broken or out of sight.
- **Check:** follow one hazard from source to end with the free camera, and write each hazard's source and end in the README.
