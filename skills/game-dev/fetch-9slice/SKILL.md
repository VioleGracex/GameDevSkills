---
name: fetch-9slice
description: "Buttons, panels, frames, bars and icons as 9-slice PNG."
---

# UI Shape Studio

718 shapes, 4,759 icons and 12 styles. Everything is drawn from outlines, so any size is sharp.

## Use the MCP tools first

They come from the `ui-shape-studio` server. They work on their own; nothing needs to be started.

| Need | Tool |
| --- | --- |
| Find a shape or icon | `shape_search` |
| Export a preset button, panel or frame | `shape_export_png` |
| Build a custom 9-slice shape | `shape_create_custom` |
| One finished icon (symbol on a plate) | `shape_make_icon` |
| Several matching icons | `shape_make_icon_set` |
| A plain white icon | `shape_find_icon` |
| Borders and settings of one shape | `shape_fetch` |
| Let the user see or edit by hand | `shape_open_gui` (`shape_server` checks or stops it) |

## Workflow

1. **Search** with one or two plain words ("sword", "pill button"). The reply includes a picture, 5 per row in list order. Choose by looking at it.
2. **Export** by exact id to a full path, inside the project's own UI folder. Files with the same name are overwritten, so check first.
3. **Look at the returned picture** before saying it is done. If the symbol is wrong, pass an exact icon id.

Keep one theme across a screen: `flat`, `soft`, `gold`, `crimson`, `emerald`, `candy`, `sunny`, `scifi`, `arcane`, `steel`, `parchment`, `glass`.

Useful options: `scale: 2` for high-resolution screens (borders scale too), `sizes: [64, 128, 256]` for icons, `states: true` for normal, hover, pressed and disabled buttons.

To hand something over for editing, pass `save_to_library: true`, then call `shape_open_gui` with the returned `savedId`.

## Using the files in Unity

- Set `Image.type` to `Sliced`. The `.meta` already holds the borders, so do not slice by hand.
- Presets without a theme export white; tint them with `Image.color`. Themed art is already coloured, so leave `Image.color` white.
- If the result has `stretchX` or `stretchY` set to false, keep that side at its exported size.
- Exporting over an existing file keeps its GUID, so prefabs stay linked.

Icons from game-icons.net are CC BY 3.0. When the result includes a `credit`, tell the user it must go in the game's credits.

## Without MCP

```powershell
node D:\VioleGracexDev\UIShapeStudio\cli.js search "sword"
node D:\VioleGracexDev\UIShapeStudio\cli.js makeicon sword --theme gold --plate Hexagon --sizes 64,128,256 --out "C:\Game\UI\sword.png"
node D:\VioleGracexDev\UIShapeStudio\cli.js fetch btn_theme_candy --states --scale 2 --out "C:\Game\UI\play.png"
node D:\VioleGracexDev\UIShapeStudio\cli.js open     # web app in the background; also: status, stop
```

`cli.js help` lists every option.

## Full description (for search)
Make game UI art with UI Shape Studio - 9-slice buttons, panels, frames and bars, plus finished icons and matching icon sets - exported as sharp PNG/SVG with Unity .meta borders. Use for /fetch-9slice, "make a button/panel/frame sprite", "make an icon", "icon set", "find a sword/shield/potion icon", "search the UI shape library", or "open UI Shape Studio".
