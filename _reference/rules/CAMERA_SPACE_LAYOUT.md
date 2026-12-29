# Camera space in level layout (third-person and any game with a camera behind or above the hero)

Person's rule, 13 Dec. Applies to every game where the camera follows the hero from outside the body: third person, over the shoulder, top-down, isometric, a chase camera on a vehicle, and fixed or rail cameras. In first-person games only the "Sightlines" part applies.

Lay out the level so the camera never has to fight it. Occlusion fade, pushing the camera in and the camera swinging away are repairs. When a layout needs them all the time, the layout is wrong.

## 0. What level designers already do (research, 13 Dec)
- **Design the camera with the level, not after it.** The camera is part of the layout from the grey box on. That's John Nesky's (Journey) point in the GDC talk "50 Camera Mistakes", and Ubisoft camera designers say the same.
- **Metrics first.** Studios build a small grey-box "metrics gym" with the real hero capsule and camera, and measure corridor, door and ceiling sizes there before building the level.
- **Corridor width = hero capsule + a camera arm on each side + margin.** The player never walks exactly down the middle. Third person needs more room than first person.
- **Doors and openings are oversized** for the camera, not the body. Gears of War's doors are huge so the camera fits through. One third-person metrics set uses doors at least 3 m wide and widened its hallways because narrow ones felt too tight on camera.
- **Ceilings clear the camera, not just the hero.** Halo's modding reference warns that a camera sitting far back clips through gaps the body passes under easily.
- **Keep a gap between the visible hero and their collision,** so the camera has a little room against walls. Otherwise the hero fades out.
- **Where a blocker must stay, make it see-through by design:** low walls, railings, lattice, glass, open shelving. A fixed-camera game avoids occlusion through the level itself.
- **Occluders are a tool, not an accident.** Use them on purpose to hide what's ahead (a reveal, a surprise), never by chance over the hero or a threat.

## 1. Keep the camera's space free while you build
Around every place the hero can walk, keep a **camera space** clear of solid blockers: the volume from the hero back to the camera, plus a margin.
- **Size:** take the game's real boom length, height and pitch from the code. Behind and above the hero, keep a clear wedge (boom length + 50 cm deep, about 1.2 x the boom wide at the camera end, up to the camera's height + 50 cm). If the camera turns freely, keep the clearance all round: a ring of radius boom + 50 cm.
- **Where it matters most:** main paths, combat areas, puzzle spots, places the hero stops (doors, levers, pick-ups, dialogue), story beats and the ending.
- **Blockers:** pillars, columns, walls, thick trees, tall props, stacked crates, hanging signs, low beams, ceilings lower than the camera's height plus 50 cm, and parked vehicles.

## 2. Place blockers so they frame the hero, not hide them
- **Pillars and columns:** put them beside the path (at least the camera space's half-width from the path's centre line), or in rows parallel to the path, never on the line between the path and where the camera sits.
- **Walls and corridors:** a corridor is at least 2 x the boom length wide, or the camera works inside its width. In a narrow passage, change the camera on purpose there (a closer, higher boom or a fixed angle) instead of letting it crash into walls.
- **Ceilings:** rooms the hero fights or explores in are at least as tall as the camera's height plus 50 cm. A low room gets its own lower, closer camera setting, eased in over 0.5 s.
- **Cover and tall props:** put them in front of the hero or to the sides of the route. Never put them where the camera usually sits.
- **Height and depth:** big objects go in the background and at the edges of the play space, where they frame the scene. The space between the hero and the camera stays open floor or low detail under knee height (rubble, grass, decals, low crates).
- **Corners and turns:** open them up with a 45-degree cut-off, a wider bend or a short wall instead of a tall one, so the camera can follow round without clipping.
- **Ledges and edges:** if the hero stands at a wall or cliff edge, leave room behind them for the camera, or turn the beat so the hero faces the wall and the camera has open space behind.

## 2b. The player never loses sight of the hero (person's rule, 23 Dec)
"It is annoying when you lose sight of the player." The fault: a colonnade, posts or trunks standing between the hero and a camera that turns freely. One thin column close to the lens covers the whole hero.
- **The limit:** in play, no more than a third of the hero is covered, and never for longer than 0.3 s, whichever way the player turns the camera and wherever the hero can walk. Something may cross in front for a moment while running past; it may never stay there when the hero stops.
- **Round places** (shrines, gazebos, colonnades, ringed plazas, groves): choose one and write it in the README.
  1. **Open middle:** the ring of columns stands at least boom + 50 cm away from every spot where the hero acts, so the camera turns inside the ring.
  2. **Open side:** columns stand only on the far side or the two flanks; the side the camera uses has low walls, steps, broken stumps under 60 cm or nothing.
  3. **Own camera:** the area eases to a closer or higher setting that stays inside the ring.
- **Fewer and further apart:** gaps between columns are at least twice as wide as the columns plus the hero's shoulders, never a fence of posts. Use the fewest that would really hold the roof (`world-logic`): four corner columns with a beam beat a ring of ten.
- **Making columns thinner is not the fix:** near the lens a thin one still hides him. Move them first.
- **Free-standing extras** (lantern posts, statues, urns, banners, trees) follow the same rule: at the edges or against a wall, never in the ring round a spot where the hero stops.
- **Same darkness:** a dark column over a dark hero loses him even when he is half visible. Keep a rim light or a brighter floor or background behind the hero there.
- **Every game with a camera outside the body also has the safety net** in section 4, working in the first playable build. Placement handles the usual case, the net handles the odd angle.

## 3. Sightlines (every game, including first person)
- From every spot where the player decides something, the objective, the threat and the next path are visible without moving the camera into a corner.
- An enemy, boss or hazard that can hurt the hero is never hidden behind a pillar or prop from the usual camera angle while it attacks.
- Bosses, arenas and timed sections have open floors: rings of pillars stand outside the fighting space.

## 4. Repairs, in this order, only where layout can't solve it
1. Move or resize the blocker (preferred).
2. Give that area a different, still camera setting (higher, closer or fixed), eased in.
3. Soft occlusion fade on props and free-standing pieces: columns, posts, trunks, statues, crates (`_reference/CAMERA_OCCLUSION_FADE.md`). Never walls, floors, roofs or the map's shell. If the person has said no fading in a game, that wins there: use 1, 2 and a camera that slides smoothly round the blocker.
4. Pushing the camera in (spring-arm collision), as a safety net only. It never happens on a main path in normal play.

## 5. Check before review stop 1
- Before building the level, build a small metrics gym under `_work/` (or one corner of the level) with the real hero and camera: a corridor, a door, a low ceiling, a pillar row and a corner. Turn the camera all round in each, and set the numbers you'll build to.
- From a top view of the level, draw or overlay the camera space along the main path, and move every blocker that cuts into it.
- In a test session, log how often occlusion fade or camera push happens: `QA-VIOLATION camera-crowded <area> <seconds>` when the camera is pushed in by more than 25% of the boom, or a fade runs, for over 1.5 s at a time on a main path or in a fight space.
- **Turn test:** at every spot where the hero stops (pick-up, lever, door, fight, dialogue), and every 5 m along the main path, take play-camera stills at 8 headings, 45° apart, with the normal boom. In each one at least two thirds of the hero shows. A failed heading is fixed by moving the blocker.
- Log `QA-VIOLATION hero-hidden <blocker> <seconds>`: trace from the camera to the head, chest, hips and both feet; it fires when 2 or more of the 5 are blocked by something not faded for over 0.3 s in play.
- Look at a few stills of the play camera in each section, at the busiest spot. The hero and the threat are both visible, and nothing large sits between the camera and the hero.
- Write each area's camera choice in the README (default boom, any area with its own setting, and why).

## Sources
- [GDC Vault: 50 Camera Mistakes (John Nesky)](https://gdcvault.com/play/1020460/50-Camera)
- [Notes on the talk](https://matellion.blogspot.de/2016/08/50-common-game-camera-mistakes-and-how.html)
- [Carthage College: Level design III (corridor width)](https://sites.google.com/carthage.edu/game-design/lessons/level-design-iii)
- [GamesRadar: why doors are so big in games](https://www.gamesradar.com/why-are-the-doors-so-big-in-video-games-some-developers-explain)
- [Level design metrics (Temple of Haoma)](https://coreydelorenzo.squarespace.com/designblog/2019/6/22/level-design-metrics)
- [Halo player stats (ceiling and camera clearance)](https://nikon.bungie.org/misc/hek_tutorial/references/general/halo_player_stats.html)
- [Game Developer: Level design for melee combat](https://gamedeveloper.com/design/level-design-for-melee-combat-systems)
- [Game Developer: The metrics of space](https://gamedeveloper.com/design/the-metrics-of-space-tactical-level-design)
- [Unreal Engine: Six ingredients for a dynamic third person camera](https://www.unrealengine.com/tech-blog/six-ingredients-for-a-dynamic-third-person-camera)
