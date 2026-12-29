# Pre-test checklist for every new game

Read this before the first line of gameplay code, and finish every item before the person plays the game for the first time. Every line is a check that can fail. The reason for each group is in `REPEATED_MISTAKES.html` in this folder.

How to use it: for each item, either fix it or write the one-line result (pass, or what you changed). Look at a real full-size game frame for every visual item. A passing log is not enough. Do not record video, do not run film passes, and do not add QA suites the person did not ask for. One autoplay run and the frames for each item are the whole check.

---

## A. Physics

- [ ] **Banners, flags, cloth and hanging ropes:** each one stays attached to its pole or hook at the strongest wind. It does not pass through a wall, a pillar, a prop or the player. A single frame at peak gust, from the play camera, shows it bent clear of everything.
- [ ] **Wind:** wind strength changes in gusts, not in a steady loop. No sway is faster than about 1 cycle per 2 s. Nothing in the scene drifts through solids.
- [ ] **Falling and landing:** a thrown or dropped object lands on the floor, settles within about 2 s, and does not bounce forever or jitter. The hero's fall speed and landing dip feel weighty, not floaty or rubbery.
- [ ] **Knockback and impacts:** nothing is thrown past the edge of the map. Every impact has a cause on screen, and the object lands clear of walls.
- [ ] **Stacking:** a prop resting on another touches only at its base. Two props never interpenetrate by more than 1 cm.
- [ ] **Physics bodies sleep** once still. No object simulates forever.
- [ ] **Gravity and jump height** match the idea's feel. Test them with one jump from the start, not by reading the numbers.
- [ ] **Debris and rubble** is solid enough to stop bodies, and no body gets stuck on it. A body stuck on rubble has a way out (kick aside, walk round or step up).

## A2. Shimmer on fine detail (ChalklineClimb, 6 Dec)

- [ ] **Printed textures (labels, bar codes, signs, posters):** no stroke thinner than 1/40 of the print's width. A bar code has at most about 12 thick bars, and text is 1 to 2 big lines, never fine print.
- [ ] **Thin geometry (railings, bars, wires, grilles, fences):** at least 2 screen px wide from the play camera, and gaps at least as wide as the bars. If a part can't be made that thick, make it thicker, use fewer of them, or bake it into a texture with mips.
- [ ] **Textures keep their mips:** printed textures may be never-stream, but never NoMipmaps.
- [ ] **Scan before recording:** hold the camera still for 2 s on each dressed area (free camera or capture), then run `python _tools/shimmer/shimmer_scan.py <frames|video> [--start s --dur 2]`. It must PASS. `shimmer_heat.jpg` marks any sparkling pixels in red.

## B. Clipping and collision

- [ ] Every visible solid has a collider that matches its visual size, measured from its bounds. No collider is a guessed size.
- [ ] **Capsule covers the widest pose (ChalklineClimb, 6 Dec):** the hero's collision radius is at least the mesh's half-width with arms, hands, feet and held items at their widest in every clip the hero plays (idle, walk, run, jump, fall, land, climb, carry, throw, every action and reaction), measured by sampling the posed bones of every clip, plus 2 cm. A pose that reaches further than the capsule (a jump flail, a swing, a reach) instead gets a check against walls: blend to a tucked pose, or move the hero back, so no limb or held item passes through a solid in any clip. A thin body capsule with arms sticking out lets the arm slide into walls.
- [ ] **Small reachable dressing blocks the hero:** every floor prop the hero can reach (markers, cards, tents, tools, cups), even one with no collision of its own, gets a hidden pawn-only box at least 2x the step height tall (camera and traces ignore it). Nothing the hero can reach is walk-through.
- [ ] The hero, every enemy and every carried object is walked into every solid, from several sides. None ends up inside, and none passes through.
- [ ] **Hands, weapons and held objects** stop at walls. A hand pressed against a wall does not show through it, and the object stays in the hand. Check at full size from the side.
- [ ] **Limbs and bodies** of characters do not pass through each other or the body, at rest or in each action pose.
- [ ] **Nothing is placed inside geometry:** every prop is placed by tracing down to the floor and checked against what is already placed.
- [ ] **Doors, hatches and gates** fill their opening exactly, with the jamb covered and no gap to see through. A door that floats above its frame is a fail.
- [ ] **Stairs and steps:** the hero steps up a step and does not catch on its edge.
- [ ] **Roofs and ceilings** have collision, so nothing rises through them.
- [ ] **Edge of the play area:** the hero cannot fall off into a void. If they can, the fall ends in a clear way (a fade, a respawn or a fail state), not a long drop into nothing.

## C. Camera

- [ ] The camera is never inside a solid. It pulls in when a wall is behind it, and never passes through a wall or ceiling.
- [ ] Nothing hides the hero: no ceiling, pillar or prop sits between the camera and the hero. Fix the camera position, never hide or remove the object.
- [ ] The whole hero stays in frame at normal play. The feet sit about three quarters of the way down the frame.
- [ ] The camera never looks at a void, a flat card or a cut-out edge. Turning fully round (up, down, left, right) shows only real scene.
- [ ] No shake, sway or drift except at a story beat. Idle sway is small.
- [ ] Cut cameras change in one frame. A cut never blends through a wall.
- [ ] **First-person arm and held object** stay clear of walls: when the hero stands against a wall, the arm does not clip through it, and the held object does not show through it. Check at full size.
- [ ] Mouse speed 1.00 turns 50° per 1000 mouse counts (the same in every game), and the setting is a draggable slider with its number beside it.
- [ ] Look sensitivity and invert-look (if the settings have them) really change the camera.
- [ ] The camera's near clip does not cut the first-person arm or a held object.

## D. The twelve repeated mistakes

Each item is a check. See `REPEATED_MISTAKES.html` for the cases that caused it.

- [ ] **Flicker:** no two faces within 1 cm of each other, except a decal 0.5 to 1 cm off its wall. No light flickers faster than 5 cycles a second.
- [ ] **Overlap:** every placed prop is tested against every prop already placed. A hit over 1 cm logs `QA-VIOLATION prop-overlap`.
- [ ] **Colliders:** see section B. Size from measured bounds.
- [ ] **Deformation:** each hand, wrist, face and wing pose is checked from the play camera and from the side, at full size. No pinched wrist, folded face or wing that bends backward.
- [ ] **Animation:** each clip plays on the right object, blends in over 0.15 to 0.3 s, and has an idle, a walk, a landing and a reaction. No limb is frozen while the body moves.
- [ ] **Unexplained movement:** every visible motion has a cause on screen in the same frame. Nothing moves or stops for no reason.
- [ ] **Simple shapes:** every in-world prop class has its own real mesh. Breakable objects, lootable objects and decor look different at a glance. No flat painted art on walls. No placeholder primitive is left.
- [ ] **Background:** from the highest play angle and from the edge of the play area, the horizon shows real 3D ground and sky. No sky card with hard edges, no cut-out cones and no void.
- [ ] **Light and shadow:** no shadow or light switches on or off by distance inside the play area. No shadow draws a shape that is not in the mesh. No light sits so close that it lights only one side of an object.
- [ ] **Mechanics:** every mechanic in the idea has one visible use, and the autoplay run and the player can each tell it apart from the others. The rule for each mechanic is written in the README before code, and is not changed between rounds without a reason.
- [ ] **QA cost:** one real frame per visual fix and one autoplay run. No film passes until the person asks. Captures are kept small and deleted after review.
- [ ] **3D models:** each model is compared with a model from a shipped game at full size, and its sockets sit where the real part must sit.

## E. Before the person's first test

- [ ] The editor build is READY (`editor_ready.py check <Game>` ends in READY).
- [ ] One autoplay run goes from the title to the ending with zero `QA-VIOLATION` lines and no `Ensure condition`, `Failed to compile` or `LoadErrors` in the log.
- [ ] One frame from the play camera has been looked at for each section A to D item that applies, and the result is written in the game's kanban or README.
- [ ] **Values move:** take a hit, spend and gain something, and step a settings slider by key: every bar, slider and counter slides to its new value, and the "-15" style number shows where the game uses it (UI_RULES "Values move, never snap").
- [ ] Lose, press Try again: no frame between the fade and play shows the title menu, logo, title camera or cursor (UI_RULES "No title flash after a reload").
- [ ] The kanban and the submit page are up to date (`kanban.py <Game>` and `submit_page.py <Game>` ran after the last change).
- [ ] The person has been told: what to test first, where the build is, and what to reply.

## Feel and life (from a Claude-made samurai game, 12 Dec)

Source: https://www.youtube.com/watch?v=rAht11qJka0. Seen in the video, not yet tried by us. Plan these at the start. Skip a line when it doesn't fit the game; never add a feature the idea doesn't need.

- [ ] **Hit timing is measured, not guessed:** play each attack clip once against a row of dummies at different distances, log the frames where the weapon really touches, and use those as the hit window. The hit, sound and reaction start on the touch frame.
- [ ] **Finishing blow has an impact frame:** one black and white (or two-colour) flash of 2 to 3 frames, only on a kill or finisher, never repeated quickly, and it stays inside our flicker rules (no more than 5 cycles a second, no long full-screen effect). Try it on one move and look at it first.
- [ ] **Finisher order:** the enemy goes limp only after the finisher has ended, never during it.
- [ ] **Each area has its own light:** sun colour, fog and fill ease to the new area over 1 to 2 s as the hero walks in. Exposure stays in our range and the hero stays easy to see.
- [ ] **The world reacts:** leaves, grass and bushes near the path bend as bodies pass, and light props (pots, crates) break with debris when hit.
- [ ] **Sounds are picked by ear, by the person:** Claude can't hear. It can measure length, loudness and peaks, but that does not say a sound fits. Give the person a short list of the main sounds (file, where it plays) to accept or reject, once, early.
