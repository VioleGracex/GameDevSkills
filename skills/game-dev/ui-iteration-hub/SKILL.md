---
name: ui-iteration-hub
description: "UI hub: one page with every UI concept, mockup and screenshot of a game. Use whenever UI pictures are made or reviewed."
---

# UI Iteration Hub (`ui-iteration-hub`)

One page per project holds every UI iteration ever made, so the person compares rounds in one place.
It is a local, self-contained HTML file that opens straight from disk. Never publish it as an artifact.

## Files in this skill
- `make_hub.py`: builds the page from a config (JSON, or a `.py` that defines `CONFIG`). Version globs expand to one version per file, sorted by number.
- `hub_template.html`: layout and behaviour, with no colours. It works without localStorage (file:// in embedded browsers blocks it), and has no `alert()`; it shows toasts instead.
- `dashboard.py`, `dashboard.html`: the page that lists every project's hub, and its desktop icon.
- `themes/`: `dark-crimson.css` (the neutral dark default) and `diary-park.css` (cream paper, polaroid cards with washi tape, ticket pills and rubber-stamp statuses).
- `example_config.json`: a starting config.
- `starter/`: a small sample project with placeholder pictures. Run `python make_hub.py starter/Concept/_tools/hub_config.json`, then open `starter/Concept/MyGame_UI_Iteration_Hub.html` to see the hub working.

## Project name (required)
The project name is always in the HTML file name, the browser tab and the page heading, so hubs of different games are never mixed up.
`make_hub.py` makes sure of it: it adds the name when `out` or `title` leave it out, and renames a page built earlier without it. If `project` is missing, it uses the project folder's name. After a rename, update links to the page (wiki, build scripts).
An older project has its own copy of `make_hub.py`: copy the new one over it before the next build.

## Dashboard of all hubs (automatic)
Every build adds its hub to one dashboard, `~/UI_Hubs/index.html`, opened with the desktop icon **UI Hubs**: one card per project with its newest picture; opening it shows tabs for UI, concept art, wiki, codex, library and task board. A second page of the same project (such as `*_Concept_Hub.html`) becomes a link on that card, never a second card. An open dashboard shows a new hub within a few seconds.
- Nothing to do by hand. After a build the output must say `dashboard: N projects on ...`; if it says `NOT updated`, fix that before you finish.
- A project's own `make_hub.py` without `tell_dashboard` is an old copy: copy this skill's over it, then build. For a hub built another way: `python ~/.claude/skills/ui-iteration-hub/dashboard.py --add <hub.html>`.
- `dashboard.py --icon` puts the icon on the desktop of a new PC. `dashboard.py` and `dashboard.html` stay in the skill; never copy them into a project.

## Set up in a project (about 5 min)
1. Copy `make_hub.py`, `hub_template.html` and `themes/` to `<Project>/Concept/_tools/hub/`, so the project stands alone.
2. Write `<Project>/Concept/_tools/hub_config.json` from `example_config.json`:
   - Set `project` to the game's name, and `out` to `../<Project>_UI_Iteration_Hub.html`.
   - Give it a unique `storageKey`.
   - Add one item per screen, its versions as globs such as `ui/battle_hud_v*.jpg`.
3. Run `python Concept/_tools/hub/make_hub.py Concept/_tools/hub_config.json`. If the project has a build script, call it from there.
4. Open the page in a real browser (Edge or Chrome) and screenshot it at 1920x1080 and 1280x720 before you say it is done.

## Theme it to the game (required)
The hub must look like the game's own world, not a generic dashboard.
- Copy the nearest theme to `themes/<game>.css` and change only its CSS variables and decoration: paper, metal, glass, stone, and so on.
- Take colours and fonts from the game's GDD or UI kit.
- Keep text readable on the background: card text contrast of at least 4.5:1.
- Keep the status colours distinct: approved green, iterate red or orange, pending blue or grey.

## Sections (worked out by the builder)
The page is split into folding sections in a logical order: **In the game now**, In play, Title and menus, Map/inventory/character, Story and dialogue, Results, then characters, enemies, places, props, style, rejected rounds, Archive. How the person folds them is remembered in their browser.
- A plain `cat` such as `Screens`, `UI` or `Concept` is split by what the screen is for, from its title. Any other `cat` becomes its own section. Put `"section"` on an item to choose, or `"sections": [...]` in the config for your own order.
- Give titles that say what the screen is ("Pause menu", "Victory screen"), so it lands in the right place.

## In the game now (always keep it current)
The first section shows the game as it really is: its version number (read from the engine project) and real screenshots of every UI screen. Concept art never goes here.
- **After every change to a game's UI, and before you report a new version**, take a fresh in-game screenshot of each screen you changed and add it: `python <hub>/make_hub.py --live <hub_config.json> "Pause menu" <shot.png>` (Unreal games: `python _tools/project_pages.py live <Game> "Pause menu" <shot.png>`). Same screen name each time: older pictures stay as earlier versions of the same card.
- The first playable build adds all of them: title, HUD in play, pause, settings, map or inventory, dialogue, win, lose.
- A picture from an older version is marked on its card. Clear the marks by taking the shot again, never by typing a version number.

## Stays fast with hundreds of pictures (built in)
- Every build makes small copies of the pictures in `<page folder>/_thumbs/` (needs Pillow: `pip install pillow`). Cards show those; the original loads only in the full-size view. Only new or changed pictures are made again, and git ignores the folder.
- A card loads its picture just before it scrolls into view and lets go of it far outside. A closed section makes no cards until it is opened, and a click redraws one card or one section, never the whole page.
- Never put a plain `<img src>` of an original in the template or a theme: that brings the lag back.
- A page that lags was built by an old copy: copy `make_hub.py` and `hub_template.html` from this skill over the project's own, then build.

## Every new round
- Add each new picture as a version of its screen's item: same key, next `_vN`. Make a new item only for a new screen.
- Never make a separate review page.
- Set the item's `status` and `note`. The note says what changed and what the person said.
- To keep a rejected round without it getting in the way, put "Rejected" in the item's `cat`: those cards always sort last.
- Rebuild the page and send the file.
- Each person's own statuses and notes stay in their browser's localStorage. The values in the config are only defaults.

## Controls (shown in the page's stats bar)
- **↑ ↓:** previous or next card. It scrolls into view and is outlined.
- **← →:** previous or next version of the current card.
- **Enter:** full-size view.
- **Esc:** close the full-size view.
- **Mouse:** hovering a card makes it the current card.
- Arrow keys are ignored while typing in a notes box.

## Config reference
```json
{"project": "Game", "out": "../Game_UI_Iteration_Hub.html", "theme": "diary-park", "storageKey": "game_ui_hub_v1",
 "title": "Game: UI Iteration Hub", "subtitle": "Every UI iteration in one place.",
 "links": [{"label": "GDD", "href": "../GDD/index.html"}],
 "items": [{"id": "battle_hud", "title": "Battle HUD", "cat": "Battle HUD", "status": "iterate", "note": "...",
            "versions": [{"label": "Round 1", "glob": "ui/hud_v*.jpg"}, {"label": "Live", "src": "ui/live/hud.png"},
                         {"label": "Newest only", "glob": "ui/alt_*_v*.jpg", "latest": true}]}]}
```
- `root` is optional. It is the folder the globs are relative to, and defaults to the output file's folder.
- `theme` takes a name from `themes/` or a path to a `.css` file.
- `info` on an item is an optional small line under its title.
- Items with no files are left out, so they can be added before the pictures exist.

## Full description (for search)
Keep every UI iteration of a game on ONE local HTML review page (Concept/<Project>_UI_Iteration_Hub.html, always with the project name), with a card per screen, version pills, ◀ ▶ and ↑ ↓ keys, Approved / Iterate / Pending stamps, notes, a lightbox and a copyable review summary, themed to the game. Use whenever UI concepts, mockups, screenshots or variants are made or reviewed, instead of making a new review page per round.
