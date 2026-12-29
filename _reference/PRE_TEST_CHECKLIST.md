# Pre-test checklist for every new game

Read this before the first line of gameplay code, and finish every item before the person plays the game for the first time. Every line is a check that can fail. The reason for each group is in `REPEATED_MISTAKES.html` in this folder.

How to use it: fix each item or write its one-line result (pass, or what you changed). Look at a real full-size game frame for every visual item, from a free camera: a passing log is not enough. No autoplay run, film or extra QA here. Autoplay is only for closing the v1 gate (AP-4, once), before a submission, or when the person asks because they are away.

---

## A. Physics

- [ ] **Banners, flags, cloth and hanging ropes:** each one stays attached to its pole or hook at the strongest wind. It does not pass through a wall, a pillar, a prop or the player. A single frame at peak gust, from the play camera, shows it bent clear of everything.
- [ ] **Wind:** wind strength changes in gusts, not in a steady loop. No sway is faster than about 1 cycle per 2 s. Nothing in the scene drifts through solids.
- [ ] **Falling and landing:** a thrown or dropped object lands on the floor, settles within about 2 s, and does not bounce forever or jitter. The hero's fall speed and landing dip feel weighty, not floaty or rubbery.
- [ ] **Knockback and impacts:** nothing is thrown past the edge of the map. Every impact has a cause on screen, and the object lands clear of walls.
- [ ] **Physics bodies sleep** once still. No object simulates forever.
- [ ] **Gravity and jump height** match the idea's feel. Test them with one jump from the start, not by reading the numbers.
- [ ] **Debris and rubble** is solid enough to stop bodies, and no body gets stuck on it. A body stuck on rubble has a way out (kick aside, walk round or step up).

## A2. Shimmer on fine detail (ChalklineClimb, 6 Dec)

- [ ] **Printed textures (labels, bar codes, signs, posters):** no stroke thinner than 1/40 of the print's width. A bar code has at most about 12 thick bars, and text is 1 to 2 big lines, never fine print.
- [ ] **Thin geometry (railings, bars, wires, grilles, fences):** at least 2 screen px wide from the play camera, and gaps at least as wide as the bars. If a part can't be made that thick, make it thicker, use fewer of them, or bake it into a texture with mips.
- [ ] **Textures keep their mips:** printed textures may be never-stream, but never NoMipmaps.
- [ ] **Scan before recording:** hold the camera still for 2 s on each dressed area (free camera or capture), then run `python _tools/shimmer/shimmer_scan.py <frames|video> [--start s --dur 2]`. It must PASS. `shimmer_heat.jpg` marks any sparkling pixels in red.
- [ ] **Outlines (23 Dec, styles with ink lines):** each object has one unbroken line round its whole shape, 2 to 4 px at 1080p; no thin line on every bevel or face, no double lines, no dashes from afar, no small part turned black (`ART_STYLE.md`, "Outlines").
- [ ] **Motion sparkle and blur (OvertureForACutRope, 13 Dec):** `python _tools/shimmer/material_lint.py <Game>` PASSES (it also runs in every `editor_ready.py build`): no hash/cell noise in materials, no post pass re-reading the scene at a pixel offset (ghost shadow or outline copy), no screen-fixed pattern, no torn or wavy edge teeth under 8 screen px. Then judge 8 consecutive frames of a slow camera turn at 2x crop: walls stay calm, ropes have one outline. Full story: `_reference/LESSONS_DETAIL.md` "Motion sparkle and blur".

## B. Clipping and collision

- [ ] Every visible solid has a collider that matches its visual size, measured from its bounds. No collider is a guessed size.
- [ ] **Capsule covers the widest pose:** the hero's collision radius is at least the mesh's half-width in every clip it plays (arms, feet and held items, measured from the posed bones), plus 2 cm. A pose that reaches further gets a wall check: tuck the pose or move the hero back.
- [ ] **Small props block the hero:** every floor prop the hero can reach gets a hidden pawn-only box at least 2x the step height tall (camera and traces ignore it).
- [ ] The hero, every enemy and every carried object is walked into every solid, from several sides. None ends up inside, and none passes through.
- [ ] **Hands, weapons and held objects** stop at walls. A hand pressed against a wall does not show through it, and the object stays in the hand. Check at full size from the side.
- [ ] **Limbs and bodies** of characters do not pass through each other or the body, at rest or in each action pose.
- [ ] **Nothing is placed inside geometry:** props are placed by tracing down to the floor and tested against everything already placed. A hit over 1 cm logs `QA-VIOLATION prop-overlap`. A stacked prop touches only at its base.
- [ ] **Doors, hatches and gates** fill their opening exactly, with the jamb covered and no gap to see through. A door that floats above its frame is a fail.
- [ ] **Stairs and steps:** the hero steps up a step and does not catch on its edge.
- [ ] **Roofs and ceilings** have collision, so nothing rises through them.
- [ ] **Edge of the play area:** the hero cannot fall off into a void. If they can, the fall ends in a clear way (a fade, a respawn or a fail state), not a long drop into nothing.

## C. Camera

- [ ] The camera is never inside a solid. It pulls in when a wall is behind it, and never passes through a wall or ceiling.
- [ ] Nothing hides the hero. Move the camera, or use the soft see-through fade on props, pillars and trees (`CAMERA_OCCLUSION_FADE.md`), never on walls, floors or the map's shell. Never pop an object out.
- [ ] The whole hero stays in frame at normal play. The feet sit about three quarters of the way down the frame.
- [ ] The camera never looks at a void, a flat card or a cut-out edge. Turning fully round (up, down, left, right) shows only real scene.
- [ ] No shake, sway or drift except at a story beat. Idle sway is small.
- [ ] Cut cameras change in one frame. A cut never blends through a wall.
- [ ] **First-person hands and held items never enter a wall or prop.** `FPHoldGuard` is stamped and wired, and covers the item and both hands. Walk into a wall, turn in a corridor, stand under a low ceiling, at a counter and beside a thin post: the hold retracts before it touches, eases back, and firing is blocked meanwhile. Look at full size.
- [ ] Mouse speed 1.00 turns 50° per 1000 mouse counts (the same in every game), and the setting is a draggable slider with its number beside it.
- [ ] **Camera not inverted:** mouse up looks up, mouse right turns right, the stick the same, Invert look starts Off. `look_check.py lint <Game>` passes and `v1_gate.py <Game> run look` reads the measured line.
- [ ] Look sensitivity and invert-look (if the settings have them) really change the camera.
- [ ] The camera's near clip does not cut the first-person arm or a held object.

## D. The repeated mistakes

See `REPEATED_MISTAKES.html` for the cases behind these. Overlap and colliders are in section B.

- [ ] **Flicker:** no two same-facing faces within 2 cm of each other (`_tools/zfight/zfight_check.py`), except a decal 0.5 to 1 cm off its wall. No light flickers faster than 5 cycles a second.
- [ ] **Deformation:** each hand, wrist, face and wing pose is checked from the play camera and from the side, at full size. No pinched wrist, folded face or wing that bends backward.
- [ ] **Animation:** each clip plays on the right object, blends in over 0.15 to 0.3 s, and has an idle, a walk, a landing and a reaction. No limb is frozen while the body moves.
- [ ] **Unexplained movement:** every visible motion has a cause on screen in the same frame. Nothing moves or stops for no reason.
- [ ] **Simple shapes:** every in-world prop class has its own real mesh. Breakable objects, lootable objects and decor look different at a glance. No flat painted art on walls. No placeholder primitive is left.
- [ ] **Background:** from the highest play angle and from the edge of the play area, the horizon shows real 3D ground and sky. No sky card with hard edges, no cut-out cones and no void.
- [ ] **Light and shadow:** no shadow or light switches on or off by distance inside the play area. No shadow draws a shape that is not in the mesh. No light sits so close that it lights only one side of an object.
- [ ] **Mechanics:** every mechanic in the idea has one visible use that the player can tell apart from the others. Its rule is in the README before code.
- [ ] **3D models:** each model is compared with a model from a shipped game at full size, and its sockets sit where the real part must sit.

## E. Before the person's first test

- [ ] The editor build is READY (`editor_ready.py check <Game>` ends in READY).
- [ ] The game starts from the title and one free-camera pass through the level logs zero `QA-VIOLATION`, `Ensure condition`, `Failed to compile` and `LoadErrors`.
- [ ] One frame from the play camera has been looked at for each section A to D item that applies, and the result is written in the game's kanban or README.
- [ ] **Values move:** take a hit, spend and gain something, and step a settings slider by key: every bar, slider and counter slides to its new value, and the "-15" style number shows where the game uses it (UI_RULES "Values move, never snap").
- [ ] **Fill fits its shape:** every slider and bar at 0, 3, 50, 97 and 100%: the fill follows the trough's shape, stays inside the border, and the handle stays on the track (UI_RULES "The fill follows the shape it sits in").
- [ ] **Legs match the ground:** hero, every enemy and creature, each gait at its real speed: clip speed measured, rate 0.8 to 1.3, planted foot stays on a ground mark in a side strip (MOTION_AND_CONTACT 1b).
- [ ] **Clips and walls:** every kick, leap, lunge, dodge, knockback, fall and death is measured with `clip_room.py` and played facing a wall, back to a wall, in a corner, by a prop, on stairs and at an edge: it bounces, stops, turns or slumps, and nothing goes inside (MOTION_AND_CONTACT 6).
- [ ] **A miss looks like a miss:** for each attack, by the player and against them: dodge it late, swing at empty air, stand just out of reach. Only the swing and its whoosh show: no impact effect, impact sound, flash, shake, number, flinch or HP loss (MOTION_AND_CONTACT 4b).
- [ ] **No needless flip:** pick up, hand over and place each symmetric item both ways round and from both sides: the item, wrists and body never spin 180° when both ways look the same (MOTION_AND_CONTACT 5).
- [ ] **H shows the controls:** in play, by key and gamepad, paused, and back to the same moment (CONTROLS_INPUT "Easy to learn").
- [ ] **Objective is clear:** one still per section says what to do, where and how much is left; the loss card says why (UI_RULES "The objective is always clear").
- [ ] Lose, press Try again: no frame between the fade and play shows the title menu, logo, title camera or cursor (UI_RULES "No title flash after a reload").
- [ ] The kanban and the submit page are up to date (`kanban.py <Game>` and `submit_page.py <Game>` ran after the last change).
- [ ] The person has been told: what to test first, where the build is, and what to reply.

## F. Feel and life (plan at the start; skip what doesn't fit the game)

From https://www.youtube.com/watch?v=rAht11qJka0, not yet tried by us.

- [ ] **Hit timing is measured:** play each attack clip against dummies, log the frames where the weapon touches, and start the hit, sound and reaction there.
- [ ] **Finishing blow:** one 2 to 3 frame black and white flash, on kills or finishers only, inside the flicker rules. The enemy goes limp only after the move ends.
- [ ] **Each area has its own light,** easing over 1 to 2 s as the hero walks in.
- [ ] **The world reacts:** plants bend as bodies pass, light props break with debris.
- [ ] **Sounds are picked by ear, by the person:** give them one short list of the main sounds early, to accept or reject.
- [ ] Best run: autoplay leaves the saved best untouched, and every new build starts with no best run (`_shared/BuildStamp`, `python _tools/records_check.py <Game>` says OK; settings kept). No `Saved/SaveGames` in the package.
- [ ] Bots and borders: `python _tools/nav_check/nav_check.py <Game>` exits 0 and its map was looked at: nobody leaves the level, no traps, no bot stuck, cut off or inside another (`nav-check` skill).
- [ ] Spawning: every spawn has a visible source or arrival effect with sound, nothing appears in view close to the player or inside geometry, and repeated kinds come from a warmed pool (no `QA-VIOLATION spawn-in-view`, `spawn-blocked` or `pool-alloc`). See `_reference/rules/SPAWNING.md`.
- [ ] **Hero never lost:** at every spot where the hero stops, turn the camera all the way round: at least two thirds of the hero shows at 8 headings, nothing covers the hero for over 0.3 s, 0 `QA-VIOLATION hero-hidden` (CAMERA_SPACE_LAYOUT 2b).
- [ ] Camera space (third person): main paths, fights and story spots keep the hero-to-camera space clear; no fade or camera push running over 1.5 s there (`QA-VIOLATION camera-crowded`). See `_reference/rules/CAMERA_SPACE_LAYOUT.md`.
