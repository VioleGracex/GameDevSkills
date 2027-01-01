# Moved from CLAUDE.md on 2026-12-06: read in full before writing or changing any UI

### UI framed art laws (user rule, repeated many times: breaking one is a rejected UI)
Every framed piece (plate, card, ribbon, banner, button, speech box, badge ring, bar) has a border (outline, rim, gold edge) and an inner part (the plain fill inside it).
- **Never draw text or an icon on a border.** Text and icons sit only inside the inner part, with at least 8 px clear (at 1080p) to the border on every side.
- **Nothing leaves the inner part.** If text or an icon does not fit, make it smaller or shorten the words; never let it cross the rim or spill out. Fitting the inner part beats the size minimums of the screen map.
- **Measure each piece's inner part once** (normalised UV of the fill area, from the texture's pixels) and keep it next to the code that draws the piece; place text with a fit helper from that box, never with typed offsets.
- **Icons in rings or sockets** (badges, coins, seals) stay inside the ring's inner disc: icon radius at most 70% of the inner disc radius.
- **Bars** (HP, progress) are real bar art: a rounded dark trough with an inner shadow and a rounded, shaded fill that stays inside the trough. Never a flat rectangle dropped into a slot.
- **The fill follows the shape it sits in** (sliders, HP, progress, dials, vials; person's rule, 22 Dec). Nothing pokes outside the shape unless the design means it to:
  - **Same shape:** the fill has the trough's own outline, inset evenly by the border. Round trough, round fill ends; slanted, curved, ring or bottle-shaped trough, a fill of that shape. Never a square fill in a round trough.
  - **Reveal, never stretch:** draw the fill at full length and clip or mask it to the value, along the shape's own path (a ring fills round its arc, a vial fills upwards). Scaling the whole picture squashes the end caps. A plain capsule may use a 9-slice while it is longer than its two caps; below that, mask it.
  - **Slider handle:** its centre travels from the track's start to its end, inset so the handle never leaves the track's ends. The fill ends under the handle's centre, never past it or short of it. A handle taller than the track is fine and is centred on it.
  - **Same numbers:** fill, handle, printed value and mouse hit area all come from one normalised value, clamped 0 to 1. At the minimum the fill is empty with no leftover sliver; at the maximum it reaches the inner edge exactly.
  - **Meant to stick out** (a flame tip, a glow, an ornament): write it in the game's art-style notes; it still never covers text or another UI piece.
  - **Check:** shoot every slider and bar at 0, 3, 50, 97 and 100% and look at both ends zoomed in. Any fill pixel on or past the border, a square corner in a round end, or a handle off the track is a fail.
- **Menu buttons are big:** title and pause buttons at least 360x84 at 1080p with 36 to 40 px text inside the inner part.
- Check every UI frame zoomed in on each piece before handing it over: any text or icon touching a rim is a bug.

### Screen map at 1920x1080 (16:9): every game uses it
"UI too big" and "cards overlapping at the top centre" were rejected in several games even though the rules above existed. The cause each time: no fixed places and no size limits, so each new card picked its own spot and grew to fit its text. The fix is a fixed map. All numbers are pixels on a 1920x1080 frame.
- **Design canvas.** Lay out everything on a 1920x1080 canvas. On a real screen, fit the largest 16:9 rectangle inside the viewport (centred, so other aspects get side or top bars for the UI only, not the 3D view) and scale the canvas by `s = rect height / 1080`. Never scale by width alone, never use the raw viewport size as if it were 1080p, and never let Windows display scaling (125%, 150%) change the UI. Pin Slate's DPI scale to `s`.
- **Font sizes in Unreal are points, not pixels.** Slate and canvas fonts draw at 96 DPI, so a font "size 48" is 64 px tall. Pixel sizes here are the rendered em height: set the font size to `px × 0.75 × s`. This trap alone made UI a third too big.
- **Zones.** Every piece of play UI has one zone and stays inside it. One owner per zone at a time: speech, tutorial hints, perk or shrine cards, pickups and toasts all go through the zone's queue, never drawn side by side. No piece is drawn outside the zones in play.

| Zone | Rectangle x1,y1 to x2,y2 | Size | Holds |
|---|---|---|---|
| Top left | 64,64 to 384,174 | 320x110 | readout 1 |
| Top right | 1536,64 to 1856,174 | 320x110 | readout 2 |
| Bottom left | 64,906 to 384,1016 | 320x110 | readout 3 |
| Goal line | 660,64 to 1260,124 | 600x60 | goal text, 2 to 4 words |
| Call-out | 560,220 to 1360,340 | 800x120 | centre call-outs, toasts (one queue) |
| Speech | 510,876 to 1410,1016 | 900x140 | portrait, name, one line |
| Prompt | 1496,906 to 1856,1016 | 360x110 | key icon and verb ("E  Open") |
| Kept clear | 640,360 to 1280,860 | 640x500 | the hero and the action, no UI ever |

- **Size limits in play (minimum to maximum, at 1080p).** Readout number 60 to 72. Readout label 28 to 32. Goal line 32 to 36. Call-out title 64 to 88, subtitle 32 to 36. Speech line 30 to 34, speaker name 28. Prompt text 30 to 36. Icons 48 to 64. Portrait 96 to 112. Bars at most 300x20. Card padding 16 to 24. Nothing readable under 28. A size over the maximum is as wrong as one under the minimum.
- **Text that does not fit the zone is too long. Rewrite it.** A card may shrink its text down to the minimum, never grow past its zone. Speech is one line of at most about 45 characters. A call-out is at most 4 words.
- **Area budget.** In normal play (readouts, goal and prompt) all UI covers at most 10% of the frame. With speech or a call-out showing, at most 20%, for at most 3 s at a time.
- **Full screens (title, pause, options, results).** The 3D view stays visible behind them. A centred card is at most 1120x760, its title 56 to 72, body 30 to 36, and buttons 280x64 with 32 px text, at most two side by side. A menu column is at most 420 wide with items 40 to 48 tall. The logo is at most 900x300 and does not cover the hero.
- **Before writing UI code**, draw the zone map over a real 1920x1080 capture of the game (the UI mockup step) and place each piece the game needs. A piece with no zone means one of the others must share its queue, not that a new zone is invented. Record any change to the map in the README.
- Title: a logo drawn from the world, with the hero standing large beside it and a short menu. Ending: a results card with a grade or a stamp per goal, and two buttons.
- Everything animates in and out over 150 to 300 ms. Buttons have hover, press and focus states. Every option on the options screen really does something.
- Words are short, natural and spell-checked. Text that sounds machine-written gets flagged.
- Build the UI as one painted layer from C++ with one shared kit (panel, button, slider, bar, toast, prompt), so every screen matches. Measure text at the scale it is drawn.
- Layout check, from the first HUD build: every frame, test every drawn UI rectangle against every other one, its own zone, the 64 px safe margin, the kept-clear box, and the screen boxes of the hero and the current target. Log `QA-VIOLATION ui-overlap <A> <B>`, `ui-zone <piece> outside <zone>`, `ui-oversize <piece> <size> > <max>` or `ui-area <percent>`, each when held for 0.15 s. Run it at 1920x1080, at 1280x720 and at the real capture size.
- Busy-frame check, before each review stop: force every zone to show at once (three readouts, goal, call-out, speech, prompt) and take one 1920x1080 screenshot with the zone map drawn over it. Each piece sits inside its zone with no touching, and the kept-clear box is empty. Compare it side by side with the approved mockup or the person's reference: measured heights within 10%. Any piece clearly bigger than in the reference is "UI too big", whatever the numbers say.

### Values move, never snap (every game; person's rule, 12 Dec)
- **Totals never restart from 0 (person, 18 Dec):** a new pick-up eases from the number on screen to the new total. The eased display value is never reset by a new pick-up, a screen change, a delivery or a checkpoint reload. A total falls only when the player really loses or spends something.
- **End-screen numbers are true:** they read the same run record the game rules use, never the eased HUD value. The checkpoint saves each stat. On restart, loot, kills and score return to their checkpoint values, while total time and deaths keep counting, unless the game's rules table says otherwise. Nothing is counted twice. Check: die once after a checkpoint, win, and compare every number with the log.
Any value on screen that goes up or down is seen changing. The game's real value changes at once; only the shown value eases.
- **Bars and sliders** (HP, stamina, boss bar, progress, fuel, settings sliders) slide to the new value in about 0.2 to 0.5 s, in both directions. HP and boss bars also leave a paler chunk of the lost part that drains just behind. A new bar fills up from empty.
- **Counters** (score, money, ammo, hits, time on a results card) run through the numbers in between in 0.2 to 0.8 s, never longer than 1 s. A change of 1 rolls the digit (the old one slides out, the new one in). On the end screen, a total the player already saw in play (haul, quota, score) opens at its final value; only a stat never shown before may count up from 0, once. Then the stars or grade light up.
- **Change number:** when it fits the game's style, each hit, heal, cost or gain shows its amount ("-15", "+50") beside the bar or counter, or near the character that was hit: red for a loss, the gain colour for a gain, up for about 1 s with a small rise and a fade. Changes within 0.25 s add up into one number. A short number near a character is allowed there; it never covers the hero's face or aim, or another UI piece. Draw it in the game's own font and material. Skip it where numbers break the style (a quiet story game); the bar still eases.
- **These do not ease:** a slider held by the mouse (it stays under the cursor; key and click steps ease), the first frame after a load or retry (it starts on the saved value), and a running clock.
- **The end is exact:** the shown value always lands on the real one, and a win, a loss or a "not enough" check reads the real value, never the shown one.
- **Ease in real time,** so it still moves while the game is paused, and reuse one helper per game. Working example: `Glide`, `Count`, `AddPop` in `ExampleGame/Source/ExampleGame/Private/LMHUD.cpp`.
- **Check:** change the value once and shoot 3 frames 0.1 s apart. A bar or counter already on its final value in the first frame is a bug.

### Mouse sensitivity: the same in every game (person's rule, 12 Dec)
The person found some games very slow and others fast. Each game had typed its own number, and Unreal multiplies the mouse by hidden factors (0.07 per axis, 2.5 in `AddYawInput` when `bEnableLegacyInputScales` is on), so the same number means a different speed in each game.
- **One shared default:** at `Mouse speed` 1.00 the view turns **0.05 degrees per mouse count** (a 20 cm swipe at 800 dpi turns about 315 degrees), left/right and up/down alike, in first and third person. Basis: the person found about 160 degrees per swipe too slow and ExampleGame was raised to about 330. If the person picks another speed, change it here for all games.
- **Measure it, never trust the typed number:** send a known count through the real input path (for example 1000 counts of `MouseX`) and read how far the view turned: 50 degrees, within 5%. Frame rate, mouse smoothing and camera lag must not change it. Aiming down a sight may lower it, with the reason in the README.
- **Settings control:** always a slider that can be dragged, with its number beside it ("1.00"), range 0.20 to 3.00. Keyboard and gamepad left/right move the same slider by 0.05. Never - / + buttons, never a "Low / Medium / High" button, never a bar without its number. It applies at once and is saved.
- **When:** every new game from its first playable build; a game already made gets it the next time its controls or settings are worked on.
- **Direction and enforcement (23 Dec):** mouse up looks up, `Invert look` starts Off, and `_tools/look_check.py` checks speed and direction in every build. Details: `CONTROLS_INPUT.md` "Camera look".

### Main menu and settings (universal across games, adapted to genre)
Every game uses the same universal menu flow (modeled on `ExampleGame`'s `BSHUD` / `BSGameInstance` pattern) instead of a lone "Sound: On" or "Volume" toggle:
- **Title screen controls + goal (person's rule, 20 Dec; v1 gate UI-5):** a themed controls panel beside the menu (every input the idea names, key glyph + one-word action, 28-32 px) and a goal line of 1-2 short sentences (what to do, how to win) under the logo. Both sit inside measured card art, never over the hero, and fit the full-screen size limits above.
- **Title screen:** primary Play button (genre-flavoured verb, e.g. "Begin the Song", "Enter the Barrow"), `Settings`, and `Quit`.
- **Pause screen:** `Resume`, `Restart`, `Settings` (pushes the same Settings screen and returns to Pause on `Back`), and `Title`.
- **Settings screen (universal core + genre adaptation):**
  - **Audio:** `Volume` (master slider), `Music` (or `Song`), and `Effects` sliders.
  - **Display:** `Quality` (`Low` / `Medium` / `High` / `Epic`), `Resolution`, and `Full screen` toggle, applied through `UGameUserSettings`.
  - **Controls & camera:** `Controls` sub-screen (rebindable actions + `Reset keys` for the game's genre actions). Include `Mouse speed` slider and `Invert look` toggle for 3D camera games; omit look options for fixed-camera / 2D / top-down genres, and add only genuine genre essentials (e.g. beat offset in rhythm games, scroll/zoom speed in tactics).
  - **Back:** returns to `Title` or `Pause` (same for `Esc`). Every setting really works and persists.

### Restarting levels (every game)
Restart, Retry, "Charge again" and Title never reset actors in place. Resetting in place left fallen characters snapping up from the floor into a carry pose (ExampleGame, 25 Nov).
- **Reopen the level.** Restart and back-to-Title call one function that fades to black over 0.3 s, then calls `UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this, true)))`. Every actor is rebuilt in its start pose.
- **Keep flags in the GameInstance.** What must survive the reload sits on the `UGameInstance` subclass and is read once in `BeginPlay`: skip the title, autoplay style and loop count, settings, best score. Examples: `bSkipTitle` (Restart goes straight to play) and `bFadeIn` (the new level starts black and fades in over 0.4 s).
- **Best run is the player's, and starts clean in every version (person's rule, 13 Dec).** Best score, best time, stars and grades shown on the title or end card come only from runs a person played. Autoplay (`-autoplay`, `-autoplayquit`, any capture or test switch) never reads, writes or beats the saved best, and its runs never appear as a record. The save carries the build's own stamp (`_shared/BuildStamp/BuildStamp.h`, README beside it), never a typed version number: nobody raised those, so old bests stayed (person, 23 Dec). When a new build loads a save with another stamp, it clears the best run and records and keeps only settings (mouse speed, volume, invert). `editor_ready.py build` fails a game that saves a best run without it. A packaged ZIP never ships a `Saved/SaveGames` folder. Check: run autoplay once and look at the best-run line on the title (it is unchanged). Then rebuild after any .cpp change, start the game, and see no best run.
- **Fade everything.** The HUD draws the fade as a black tile over the whole viewport, on top of every screen. Music fades out with it, so nothing cuts or pops.
- **Guard double presses.** A second press while the fade runs does nothing. The autoplay loop goes through the same function as the player's button.
- **Try again never shows the title; whether it uses checkpoints depends on the genre (person's rule, 13 Dec; replaces "every game resumes at a checkpoint" from 7 Dec).** Decide it per game, before the first playable build, and write it in the README rules table as `Retry: full restart (reason)` or `Retry: checkpoints at <sections> (reason)`. Tick it at review stop 1.
  - **A loss is a loss: full restart.** Use it when the run itself is the challenge and is scored, ranked or timed. Examples: heists and stealth runs with a score or medal, arcade, score attack, time trial, races, sports matches, survive-the-clock, roguelike runs, and puzzles graded per run. Most runs of about 2 minutes or less are this kind. A checkpoint here cheats the score, timer and stakes: a heist where getting caught just puts you back a room has no tension. Try again starts play again from its first moment, skipping the title and intro. It keeps the choices made before play (plan, loadout, difficulty) but resets everything earned in the run (haul, score, timer).
  - **Checkpoints.** Use them when the game is long, or made of sections a player should not replay for one slip. Examples: platformers, climbing, parkour and traversal, story adventures, action levels over about 2 minutes, and a boss after a long approach (checkpoint at the boss door). Place one at the start of each section, and restore the state saved there. If the game is graded, retries cost something (a count on the end card, a lower grade, or the timer keeps running), so a checkpoint is never free.
  - **How to decide.** If the idea names it, follow the idea. Otherwise, if the idea's loss line is the stakes ("lose if caught", "before the gavel") and the end card ranks score or time, it is a full restart. If losing near the end would mean more than about 60 s of replaying parts already beaten, it gets checkpoints. A mix is fine: a full restart for a short scored run, with a checkpoint only before a long final boss.
  - **The reload is the same either way.** Before reopening the level, Retry/Try again writes `bSkipTitle=true`, `bFadeIn=true` and `CheckpointIndex` (0 for a full restart, plus anything a checkpoint saved) to the GameInstance. `BeginPlay` reads them, spawns the hero there and starts play at once. Only the Title button clears them. Check: lose once (after the first checkpoint, in a checkpoint game) and press Try again. The first frame after the fade is play at the chosen point, and the log has `reload level checkpoint=<N>`, with no title screen. A Try again that shows the title is `QA-VIOLATION retry-to-title`.
- **No title flash after a reload (ExampleGame, 7 Dec: the menu showed for 6 frames after Try again).** The first frame after `OpenLevel` is long (0.3 s or more), so any menu that fades with `Alpha += Speed * Dt` is fully visible in that one frame, and the order of `BeginPlay` between GameMode, PlayerController and HUD is not fixed. So: while `GameInstance->bSkipTitle` is still set, or the GameMode has a pending start (`bStartOnTick`), the HUD never shows or fades the title, the controller never sets the title camera, title music or the menu cursor/input mode, and the run starts on the GameMode's first `Tick` (after every `BeginPlay`). The controller also has a guard: in play the view target is never the title camera. Check: step through the frames from the restart's fade-out to the first play frame (a recording at 60 fps, or `-phretry`-style dev switch plus shots): no frame shows any title element.
  - **Every fade alpha starts at 0 (ExampleGame, 9 Dec: `TitleA = 1.f` as a member default drew the full title on the first frame after Try again, then faded it out).** The title alpha is set to 1 only in the HUD's `BeginPlay` after deciding it really is the title (no pending start, no capture switch). The HUD logs `QA-VIOLATION title-flash` whenever it draws the title outside the title state. Grep every new HUD for `A = 1.f` member defaults on menu/title alphas.
  - **In a checkpoint game, Try again resumes at the checkpoint, not line 1:** save the checkpoint on the GameInstance when each section starts (`CheckLine`, clock, tally), spawn the pawn there in `SpawnDefaultPawnFor`, clear the sections already passed in `StartRun`. A checkpoint does not stop a title flash: that is the alpha rule above.
- **Check:** `grep` the run's log for one `reload level` line per restart. Shoot one frame 1 s after a restart from a lost run: every character stands in its start pose, and no fallen pose blends back up.


## Cursor waits for its screen (person's rule, 15 Dec)
The person saw the cursor pop up before the end screen. A hidden cursor stays hidden until the screen that needs it is fully visible and clickable:
- Win, loss and ending: hidden through slow-mo, the ending camera, fades and call-outs; shown in the frame the end card has finished fading in and its buttons accept input.
- Pause, title, settings: shown when the menu is drawn at full opacity, not when the key is pressed or the level loads.
- One function per game turns the cursor on (`SetShowMouseCursor(true)` plus the UI input mode), and it is called only from the menu's 'fully shown' step. `bShowMouseCursor = true` anywhere in game-over, death or win code is a bug.
- Going back to play hides it in the same frame the menu starts to close.
- Check: one still at the last frame before the end card is fully on, and one at the first frame after: no cursor, then cursor.

## Hidden UI stays hidden (person's rule, 15 Dec)
- One shared `bHudHidden` state (player toggle, photo mode, cinematic, fade) that every screen change reads.
- Never restore the HUD as a step before showing a cinematic, story card, win or lose screen: those open straight from the hidden state, so no HUD frame appears between them.
- The HUD returns only when play resumes, and stays hidden if the player hid it.
- Check: 12 frames at 30 fps around each transition (play to cinematic, play to win, play to lose, Try again); a single HUD frame fails.

## The objective is always clear
- **The objective is always clear (every game; person's rule, 23 Dec).** At any moment the player can answer: what do I do, where, how much is left, and how do I lose.
  - **Say it as an action:** a verb and a thing, with its count ("Lift 2 torcs", "Reach the gate"). Never a mood line, a place name alone or a rule.
  - **Announce it:** a new objective shows large for 2 to 3 s through the message queue with its own sound, then eases up into the goal line. The finished one gets a tick first.
  - **Point to it:** the target has one marker in the world in the game's own style, and a marker at the screen edge when it is out of view. It never covers the hero and hides when the player is there.
  - **Help when stuck:** after 15 s without progress the goal line pulses and the marker brightens; after 30 s one short hint says how.
  - **One at a time:** the next step only. The whole goal is on the title and the H panel.
  - **Losing is explained:** the danger shows before it can end the run, and the loss card names the reason and a tip ("Caught in the open. Hide in the lavender.").
  - **Check:** look at one still from each section for 3 seconds without any other knowledge and say what to do next and where. If that is a guess, the objective fails.

## Picture first, few words (every game; person's rule, 30 Dec)
"We always need icon or visual representation, people these days are too lazy to read." Picture guide: `_share/UIGuide/the UI picture guide (PDF, not in this kit)`.
- **Order: show it in the world, then an icon, then one or two words, then a sentence.** Only go to the next step when the one before is not enough.
- **Every action, item, currency, stat, upgrade, goal and warning has its own picture.** The icon is the big part; the word under it is one or two words. An icon alone is allowed only for the ones everybody knows: play, pause, close, sound, settings, heart, arrow.
- **Why the word stays:** people often read an unknown icon wrongly, and a word fixes that. The word supports the picture; it does not explain it.
- **Prompts** are the key's picture, the action's picture and a verb: `[E] (hand) Take`.
- **Upgrades show before and after:** two pictures or two numbers with an arrow ("bag 10 > 20"), never a sentence about it.
- **Goals show the thing and the count:** its picture, "2/6". Finished = a tick.
- **Costs** are the coin's picture and a number. Too expensive = the number turns red and the coin shakes.
- **Teaching:** a hand, ghost or short loop that does the move in the right place, one at a time. It goes away when the player has done it once. No page of text.
- **Danger** has a shape, a colour and a sound. Never colour alone.
- **Word limits:** button 2 words, prompt 2, tooltip 8, tutorial line 6, call-out 4. Story text is the exception: it has a portrait, one line at a time, and a skip key.
- **One icon family per game:** same line thickness, same view, same light, same corner style, drawn for the size it is shown at (48 to 64 px at 1080p). Never emoji, never two styles.
- **How much depends on the game:** arcade, action, incremental, party and mobile games almost only pictures. Story, detective and strategy games may use more text, but every line still starts with a picture (who, what, where).
- **Checks:**
  1. Hide all text and look at one still of each screen for 3 seconds: can you say what to do? Prompts, goals and upgrades must still work.
  2. Look at each icon at 48 px in one flat colour, without its word: can you still tell it from the others?

## Spacing, margins and theme (every game; 30 Dec)
All sizes at 1920x1080, on the same canvas as the screen map above.
- **One step size: 8 px.** Use only 8, 16, 24, 32, 48, 64. Anything else needs a reason.
- **Closer means together:** icon to its number 8 to 16, lines in one group 8 to 16, between groups 32, between cards 32, screen edge 64. The space inside a group is always smaller than the space around it.
- **Padding inside a card:** 24 px on all four sides (16 for small chips), measured from the inner part of the frame, not from the picture's edge. Left and right are equal. Top and bottom are equal by eye: letters without tails look too high, so move them down 1 to 3 px.
- **One left edge.** Titles, text, bars and buttons in a panel start on the same line. Two edges at most per panel.
- **Round corners fit into each other:** inner corner = outer corner minus the padding.
- **Text sizes:** choose at most four per game from 28, 32, 36, 48, 64, 72. The next size up is at least 1.25 times larger, or it looks like a mistake. Line distance 1.2 to 1.35. At most 45 letters in a line.
- **Numbers** use digits of equal width, so they don't jump.
- **Room for longer words:** leave 30% free for other languages. Test with the longest word, and with 0, 9 999 and 1 000 000.
- **Colours:** one for surfaces, one for text, one accent for "do this now", one for danger. The accent covers at most 10% of a screen.
- **Theme from the world:** write down two materials, one shape, one ornament, two fonts and four colours that exist in the game's world. Every panel, button, bar and icon uses only these. Then cover the logo: if the UI could sit in another game, it is not done.
- **Same spacing, new skin:** the numbers above never change with the theme. Only material, shape, font, colour and ornament do.
- **States:** normal, hover, focus, pressed, chosen, locked. Each differs in shape or brightness, not in colour alone. Focus is visible without a mouse.
- **Check:** draw the 8 px grid and the padding boxes over a real frame at 1080p and 720p. No text or icon touches a box line.
