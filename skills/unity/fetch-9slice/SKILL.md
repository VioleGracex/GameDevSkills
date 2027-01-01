---
name: fetch-9slice
description: "Buttons, panels, frames, bars and icons as 9-slice PNG."
---

# Fetch 9-Slice & UI Shape Studio Skill

Use this skill whenever the user asks for:
* Commands: `/Fetch_9slice`, `/fetch_9slice`
* Queries: "Custom made 9 slice fetch or create", "generate 9 slice button", "fetch 9-slice white png asset"
* Searches: "search ui shape library for suitable icon", "find sword/shield/heart icon"
* Opening the standalone UI: "open shape library", "open shape studio", "launch ui shape app"

---

## 1. Quick CLI Commands

The standalone tool is installed outside Unity at `D:\VioleGracexDev\UIShapeStudio\`.

### A. Search 5,200+ Presets & Icons
```powershell
node D:\VioleGracexDev\UIShapeStudio\cli.js search "<search terms>" [--category <category>] [--limit 10]
```
*Categories*: `Basic`, `Panels`, `Buttons`, `Cards`, `Inventory`, `Frames`, `Bars`, `Tabs`, `Banners`, `Badges`, `Angled`, `Dividers`, `Icons`, `Custom`

### B. Fetch an Existing Preset (/Fetch_9slice)
```powershell
node D:\VioleGracexDev\UIShapeStudio\cli.js fetch "<preset_id_or_keyword>" --out "<target_png_path>"
```
* Generates a crisp base-white PNG asset.
* Automatically creates `<target_png_path>.meta` with the exact 9-slice `spriteBorder: {x: L, y: B, z: R, w: T}` already set!
* In Unity, set `Image.type = Image.Type.Sliced` and tint via `Image.color`.

### C. Create a Custom Procedural 9-Slice Shape
```powershell
node D:\VioleGracexDev\UIShapeStudio\cli.js create --algo <algorithm> --width <w> --height <h> --radius <r> --stroke <s> --mode <mode> --out "<target_png_path>"
```
*Algorithms*: `RoundedRectangle`, `Rectangle`, `Pill`, `Capsule`, `BeveledRectangle`, `ChamferedRectangle`, `DoubleCutCorner`, `Hexagon`, `Octagon`, `Shield`, `Ribbon`, `Chevron`
*Modes*: `Filled`, `Outline`, `DoubleOutline`, `Inset`

### D. Find and Copy Game Icons
```powershell
node D:\VioleGracexDev\UIShapeStudio\cli.js icon "<keyword>" --out "<target_png_path>"
```

### E. Launch Standalone Desktop Web GUI
```powershell
node D:\VioleGracexDev\UIShapeStudio\cli.js gui
```
Or run `D:\VioleGracexDev\UIShapeStudio\launch.bat` directly.

---

## 2. Model Context Protocol (MCP) Tools

The MCP server is registered in `mcp_config.json` as `ui-shape-studio`:

* `shape_search`: Query shapes, 9-slices, and icons.
* `shape_fetch`: Get parameters and optimal borders `{left, bottom, right, top}`.
* `shape_create_custom`: Create arbitrary custom 9-slice shapes with custom dimensions and radii.
* `shape_export_png`: Render and save PNG + Unity `.meta` file.
* `shape_find_icon`: Search across 4,750+ game icons.
* `shape_open_gui`: Open the standalone GUI window in the user's browser.

---

## 3. Unity Integration Rules

1. **Always Base-White (`#FFFFFF`)**: Procedural 9-slice sprites are exported base-white with transparency so developers can tint them at runtime using `Image.color` or theme tokens (e.g. Navy `#102A43`, Gold `#D9A62E`, Stone `#E8D8B5`).
2. **Auto-Generated .meta**: When saving into `Assets/`, the tool automatically outputs the matching `.png.meta` file containing the calculated `spriteBorder`, eliminating the need to manually slice in the Sprite Editor!
3. **Sliced Image Type**: Always ensure Unity uGUI `Image.type` is set to `Image.Type.Sliced`.

## Full description (for search)
Fetch or procedurally create crisp white 9-slice PNG assets and game icons with automatic Unity .meta border calculations from the standalone UI Shape Studio (5,200+ shapes). Trigger with /Fetch_9slice, /fetch_9slice, "Custom made 9 slice fetch or create", or when searching the UI shape library for suitable icons or UI containers.
