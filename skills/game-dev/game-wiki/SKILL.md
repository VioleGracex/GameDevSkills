---
name: game-wiki
description: "Game wiki, codex, GDD or lore site: make one or add characters, levels, story and art."
---

# Game wiki (`game-wiki`)

One config file and one command make a whole wiki. The pages open straight from disk, without a server or internet.
The wiki is built from the project's own files, so the art, story and task list never have to be copied by hand.
Keep it local: never publish it unless the person asks.

| Page | What is in it |
|---|---|
| `index.html` | Hero picture, then the sections you choose: facts, story steps, levels, places, cast, doors to other boards, progress |
| `codex.html` | Characters and enemies: search, group filters, and a full profile for each (Esc closes, left and right arrows go to the next one) |
| `library.html` | Story chapters, world notes and design documents, from markdown |

## See it work first
```
python make_wiki.py starter/GDD/src/wiki.json
```
Then open `starter/GDD/index.html`. The sample has three characters, one enemy, three levels and four documents, all invented.

## Set up in a project
1. Copy `make_wiki.py`, `templates/` and `themes/` to `<Project>/GDD/src/`. Copy `starter/GDD/src/wiki.json` and `characters.json` there too.
2. Read the project before writing anything: its design documents, story files, character data and art folders. List what exists and what is missing.
3. Fill in `wiki.json`. Point `data`, `src` and `img` at the real files. Never invent lore, stats or names to fill a gap; leave the field out. The page then says "No story written yet" or shows the first letter instead of a picture.
4. Theme it to the game (below).
5. Build: `python GDD/src/make_wiki.py GDD/src/wiki.json`
6. Check: the same command with `--check`. It must say `0 problem(s)`.
7. Look at real screenshots at 1920x1080 and at phone width: the home page, the codex, one full profile and one library page.

If the game's data lives in engine files (Unity assets, JSON, spreadsheets), write a small script that exports it to `characters.json` and run it before the build. Don't retype it.

## Theme it to the game (required)
- Start from `themes/dark-throne.css` (dark fantasy: stone, crimson, gold) or `themes/paper-file.css` (evening sky, cream paper files, stamps and sticky notes).
- Save it as `themes/<game>.css`, change the variables, and add decoration from the game's own world below them. Use the game's own art for the hero.
- Set `"theme"` to that name.
- Text contrast is at least 4.5:1, on the page and on the profile sheet.
- One accent colour. No emoji as icons, no gradient text, no rows of identical rounded boxes.
- Game fonts: put the files in `<out>/fonts/` and add `@font-face` to the theme with `url(fonts/...)`. Check the licence.

## Keeping it up to date
- **New art:** save it with the next number (`mara_v2.png`). A path with `*` always takes the highest number. To pin a chosen version, write its full name.
- **New character or enemy:** one more entry in the data file.
- **New chapter:** one more markdown file that matches the pattern.
- **Spoilers:** `"spoiler": true` on a codex entry or a library document hides the text until it is opened. The name and picture stay visible.
- Rebuild after every change, and never edit the built HTML by hand.

## Config reference (`wiki.json`)
All paths are relative to `root`. `root` and `out` are relative to the config file, and default to `../..` and `..`.

| Key | Meaning |
|---|---|
| `title`, `short`, `tagline`, `footer`, `lang` | Name, short name for the menu, one sentence, last line, language code |
| `theme` | A name from `themes/`, or a path to a `.css` file |
| `hero` | `kicker`, `bg`, `figures` (up to two `{src, alt}`, cut-out pictures), `buttons` (`{label, href}`) |
| `sections` | The home page, in order. Each has `id`, `type`, `title`, and optionally `lead` and `nav` (menu text, or `false` to leave it out) |
| `codex` | Tabs: `id`, `label`, `data` (a JSON file) or `entries`, `groups` (order of the filters), `colors` per group, `sort` (`false` keeps the file's order) |
| `library` | Groups: `group`, `docs` (`src` file or pattern, `title`, `id`, `spoiler`) |
| `codexTitle`, `codexLead`, `libraryTitle` | Page names and intro line |

**Section types**
| `type` | Needs |
|---|---|
| `text` | `text` (markdown) or `src` (a markdown file), `img` |
| `facts` | `items`: `title`, `text` |
| `steps` | `items`: `title`, `text`. For acts, timelines and turn order |
| `cards` | `items`: `title`, `text`, `img`. For places and factions |
| `levels` | `items`: `title`, `text`, `img`, `facts`, `n` |
| `cast` | `items`: ids from the codex |
| `doors` | `items`: `title`, `text`, `href`, `img`, `stat`. For the kanban, UI hub and galleries |
| `progress` | `tasks`: a JSON file with `{"cards": [{"title", "status"}]}`, status `todo`, `doing`, `blocked` or `done` |

**Codex entry:** only `name` is required.
`id`, `name`, `title`, `group`, `meta` (short list: class, race, age), `image`, `thumb`, `views` (`[{label, src}]`: chibi, moves, expressions, old versions), `quote`, `lore`, `facts` (`{"Height": "168 cm"}`), `stats` (`{"Health": 90}` or `{"Health": {"v": 90, "max": 120}}` for a bar), `skills` (`[{name, cost, text}]`), `stamp`, `note`, `spoiler`.

**Links:** `#story` goes to a section, `codex.html#mara` to a profile, `library.html#world` to a document (its file name in lower case, with `-` for spaces and symbols; `_` stays). Anything else is a file in the project or a web address.

**Markdown it understands:** headings, bold, italic, code, lists, tables, quotes, pictures, links, rules. Nested lists become one level.

## Stays fast (built in)
- Pictures load just before they scroll into view. The codex makes 60 cards at a time, however many characters there are, and a profile lets go of its big picture when it closes.
- Pictures inside library documents get small web copies too, and keep their place while loading, so the text does not jump.
- A project's own `make_wiki.py` and `templates/` are copies: to speed up an older wiki, copy this skill's over them and build. If the project has its own build script, run that one, not `make_wiki.py` directly.

Pillow (`pip install pillow`) is optional. With it, big pictures get small web copies in `<out>/img`; without it, the original files are used.

## Full description (for search)
Build and maintain a local wiki for a game - a home page with story, levels, places and progress, a searchable character and enemy codex with full profiles (art, stats, skills, quotes, lore, stamp, note), and a library that turns the project's own markdown files into readable pages. Use when someone asks for a game wiki, GDD site, lore site, codex, character files or profiles page, or wants new characters, levels, story chapters or art added to one that exists.
