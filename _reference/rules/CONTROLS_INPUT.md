Full text of these CLAUDE.md sections, moved here word for word on 2026-12-22. CLAUDE.md keeps the short form. Both apply; paths are relative to the games root.

## Controls and input: test like a player (user rule)
Code that compiles and an autoplay that wins do not prove the controls work. The person keeps finding "hero doesn't walk where I click" and "mouse sensitivity too low". On every new game and every fix round, test the controls through real key, mouse and gamepad input on the same path a player uses (never by calling the gameplay function directly), and fix what feels wrong before handing over.
- **Direction.** W/stick-up moves away from the camera, A/D strafe left/right on screen, the hero turns to face its move direction smoothly. Check after any camera change.
- **Click-to-move / click-to-aim.** The hero goes exactly where the cursor clicked (deproject the cursor, trace to the ground, path there). Click near, far, left, right, behind the hero, on a prop and on an unreachable spot: it walks to that point or the nearest reachable one, never the opposite way, never a stale earlier target. The cursor's hot spot matches the point used.
- **Mouse feel.** Default look sensitivity is the same in every game (person's rule, 12 Dec): 0.05° per mouse count at `Mouse speed` 1.00 (a 20 cm swipe at 800 dpi turns about 315°), measured through real input, never a number typed per game. `Mouse speed` is always a draggable slider with its number beside it (0.20 to 3.00), never buttons. Details: `_reference/rules/UI_RULES.md` ("Mouse sensitivity: the same in every game"). The slider and `Invert look` apply at once and persist. Zoom and scroll have sensible steps.
- **Buttons and menus.** Every button works by mouse click, keyboard (arrows/Enter/Esc) and gamepad; the click lands on the button as drawn (DPI/screen-map scale applied to hit boxes); hover, press and focus show; one click fires once. Esc opens/closes pause from play and goes back from sub-screens.
- **Cursor waits for its screen (person's rule, 15 Dec):** a hidden cursor never appears before the screen that needs it is fully on: through a win, loss or ending's slow-mo, camera move and fade it stays hidden, and shows in the frame the end card finishes fading in and takes clicks. Same for pause, title and menus. Show it from one place (the menu's "fully shown" step), never from the moment the game ends (`UI_RULES.md`).
- **Input mode.** The cursor shows and works in menus, hides and is captured in play (or stays visible in click-to-move games); after pause, restart, title and alt-tab, input still works and no key stays stuck down.
- **Responsiveness.** An action starts within about 0.1 s of the press; no input is eaten during fades or call-outs except where the game shows why. Every on-screen prompt's key really does that action, and rebinding changes both.
- **How.** One short input check per game drives real input events through the PlayerController and logs `QA-VIOLATION input <action> expected <x> got <y>`; then one look at a real frame for each fix.

## Camera look: never inverted, always the standard speed (every game; person's rule, 23 Dec)
Enforced: `python _tools/look_check.py lint <Game>` runs in every `editor_ready.py build`, and a FAIL is not handed over.
- **Direction:** mouse right turns the view right, mouse up looks up. The right stick does the same. The same holds everywhere the player looks or aims: on foot, aiming, in a vehicle, at a mounted gun, in a scope and in a free camera. A pitched flight game may use a flight stick's pull-back only if `idea.json` says so, and the title shows it.
- **`Invert look` starts Off** and is the only thing that flips it. It flips up and down only, never left and right, for mouse and stick alike. A test or autoplay never leaves it saved as On.
- **Speed:** 0.05° per mouse count at `Mouse speed` 1.00, the same for left/right and up/down, slider 0.20 to 3.00. A new player never has to open Settings to play comfortably. No acceleration, no smoothing, the same at 30 and 60 fps.
- **Stick:** full tilt turns about 150 to 190° a second across and 100 to 130° up and down, with a 0.15 to 0.2 dead zone and a soft start near the centre. Stick look is multiplied by frame time; mouse look never is.
- **Aiming** may slow the look to 0.5 to 0.8 of normal, eased, never less.
- **Why it goes wrong in Unreal** (all three hide in the engine, so the typed number lies):
  - Every mouse count is first multiplied by 0.07, unless `DefaultInput.ini` sets the MouseX, MouseY and Mouse2D axes to 1.
  - `AddYawInput` and `AddPitchInput` multiply by 2.5 and **-2.5** while `bEnableLegacyInputScales` is on, which is the default. So the minus sign in many tutorials is right with it on and **inverts the camera** with it off.
  - A Negate modifier on an Enhanced Input action flips it once more.
  - Simplest safe way: legacy scales off, the three axes at 1, then `Yaw += X * 0.05 * MouseSpeed` and `Pitch += Y * 0.05 * MouseSpeed` with no minus.
- **Proof, measured and not read from the code:** the input test starts at `Mouse speed` 1.00 with Invert look Off, sends 1000 counts right, 200 counts up, then the stick right and up for 0.2 s each, all as real input, and logs one line (degrees, + is right and up):
  `QA-LOOK right=+50.0/1000 up=+10.0/200 padright=+12.0 padup=+6.0 speed=1.00 invert=0`
  Then `python _tools/v1_gate.py <Game> run look` reads it (gate item CO-2). Start level, so the up and down limits do not cut the turn short.

## Easy to learn (every game; person's rule, 23 Dec)
A first-time player, or a reviewer watching the video, understands the controls without reading the README.
- **Few keys:** movement and camera plus at most five gameplay actions. One key does one kind of thing; everything you use, take or open is the same key (`E`). A pitched input stays as `idea.json` names it; make it easy, never remove it.
- **Usual places:** WASD move, mouse look, Space jump or vault, Shift run or dodge, C or Ctrl crouch, left click main action, right click aim or second action, E use, Esc pause, H controls. Differ only when the idea asks.
- **`H` shows the controls again at any time in play,** gamepad View button too. It pauses the game, shows the same controls panel as the title plus the current objective, and closes with H, Esc or B back to the exact moment. No key pressed under it leaks into play. Not during a cinematic or an end screen. If the idea already uses H, use F1 and say so on screen.
- **Tell them it is there:** `H Controls` sits on the title panel and in the pause menu, and shows small in play for the first 10 s of a run and again after 15 s without progress, then fades.
- **Teach in play, one at a time:** the first time an action is useful, its prompt shows key + verb beside the thing ("E Lift"), stays until the player does it, and does not return once done twice. Never a wall of text, never two new actions at once. The first use of each action is in a safe place.
- **Show the right buttons:** prompts, H panel and title follow the device in use and any rebinding.
- **Forgiving:** a press up to 0.15 s early still counts, a jump works up to 0.1 s after leaving an edge, and timing windows start wide and tighten later.
- **A refused press says why** (a short sound and two or three words, "Too far", "Needs a torch"), never silence.
- **Check:** real H press standing, moving, mid-attack and with a gamepad: panel readable at 1080p, game paused, same state after closing, `QA-VIOLATION input` 0.
