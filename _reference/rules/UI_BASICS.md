Full text of these CLAUDE.md sections, moved here word for word on 2026-12-22. CLAUDE.md keeps the short form. Both apply; paths are relative to the games root.

## UI
The UI must come from the game's own world. Plain navy or cream rounded cards that could sit in any game are rejected as generic.
- One concept from the world: a livestream overlay for a hive, bank paperwork for a reef, pool signage for a swimming pool, toy-plastic casings for a workshop. Cards, fonts and colours all follow it. Never reuse another game's UI kit.
- At most three live readouts, each one number with an icon and a one-word label, in its own corner zone. Add one goal line of two to four words that counts progress.
- **Hidden UI stays hidden (person's rule, 15 Dec):** once the HUD is hidden (player toggle, photo mode, a cinematic, a fade), it never flashes back for even one frame before a cinematic, story card, win or lose screen appears. Hiding is one shared state that every screen change reads; end screens and cut-scenes open straight from the hidden state, and the HUD comes back only when play resumes (and only if the player had not hidden it). Check the frames around every transition.
- **Title page shows controls and goal (every game; person's rule, 20 Dec):** the title page carries a themed controls panel (every input the idea names, key + one-word action) and a 1-2 line goal / how-to-win, readable at 1080p. v1 gate UI-5.
- Centre call-outs for about 1.5 s at each beat. Story speech is one line at a time with the speaker's name and a small portrait.
- Size every card from its measured text, with clear padding on all sides. Text never touches an edge, spills out or touches another line.
- Contrast at least 4.5 to 1 against the scene, checked on the brightest and darkest frames. The accent colour contrasts with the scene's main hue.
- No UI over the hero, over the action or over another UI piece. No labels, health bars or name tags over other characters. Messages go through one queue, one at a time, and stay at least 2 s.
- **Values move, never snap (every game; person's rule, 12 Dec):** bars, sliders and counters ease to a new value in both directions (0.2 to 0.8 s, never a jump), and where it suits the game's style a "-15" / "+50" shows beside the HP bar or counter, or near the character that was hit. Details and check: `_reference/rules/UI_RULES.md` ("Values move, never snap").

### UI details: read `_reference/rules/UI_RULES.md` in full before any UI code
It holds the framed-art laws (text and icons only inside the measured inner part, real bar art, big menu buttons), the 1920x1080 screen map with zones and size limits (font px x 0.75 x s), the universal title/pause/settings menus, and the restart-by-reopening-the-level rule, and when Try again uses a checkpoint (by genre) or restarts in full. Breaking any of them has been a rejected UI or a rejected restart.
