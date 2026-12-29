---
name: web-ui-to-unity
description: "Copy a web screen into a Unity prefab element by element."
---

# Web UI → Unity sprite pipeline

Use when the user wants a Unity UGUI prefab to match a web version of the same screen ("extract pngs from the web ui and assign in unity"). Faithful because it uses the real web-rendered pixels (fonts, gradients, icons, bevels), not procedural re-creation.

## Hard constraints (always)
- **Never auto-execute UGUI edits.** All prefab-mutating C# runs one-shot via `mcp__unity__run_script` from files under `AgentScripts/` (OUTSIDE `Assets/`) so nothing runs on domain reload. Do NOT drop `[InitializeOnLoad]`/Editor auto-runners in `Assets/`.
- **After every change:** `recompile` → poll `recompile_status`; `console_status` must show `consoleErrors:0`, `compilationFailed:false`. Then a quick `eval` structural check (and optionally `capture_game_view`).
- Comply silently with Write/Edit size limits (chunk with Edit); never suggest switching tools.

## Decide what to bake vs keep live
- **Bake into a flat transparent PNG** (then hide the live TMP behind it): fully static chrome — panel bg + border/glow, title, icons/badges, and buttons *including* their icon+label.
- **Keep live** (do NOT bake, just position/style): anything dynamic or stateful — score/count numbers, localized text, toggles, sliders, tab-switched content, selected-state tints. For those, skin with tintable/9-slice sprites + state sprites instead of flat cut-outs.
- A modal is usually **hybrid**: bake the static frame, overlay live dynamic values.

## Pipeline
1. **Source of truth:** find the web component (`Assets/_Game/Web_Version/**/*.tsx`) and the reference PNG in `Web_Version/References/`. Copy the exact Tailwind classes.
2. **Unity target:** read the `*ModalUI.cs` serialized fields and dump the prefab hierarchy via `eval` (depth-limited, cap output ~7k chars — never `get_scene_hierarchy`, it's huge). Note which TMPs are dynamic (keep) vs static (hide).
3. **capture.html** (`AgentScripts/webextract/`): standalone page, `class="dark"`, transparent body, Tailwind CDN + Cinzel + lucide UMD. Reproduce the modal with the exact classes. Give each exportable element an `id`; mark interactive/dynamic children with a shared class (e.g. `defchild`) so the panel-only shot can hide them. For a soft outer glow (box-shadow), screenshot a padded wrapper, not the bordered element (element.screenshot clips to the box).
4. **capture.mjs**: `puppeteer-core` + installed Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe`), `headless:'new'`, `deviceScaleFactor:2`, wait `document.fonts.ready` + ~800ms. `el.screenshot({omitBackground:true})` per id. Also measure each element's rect → `out/sizes.json`. Run: `node capture.mjs` (npm i puppeteer-core first if needed).
5. **Assign script** (`AgentScripts/Assign<Modal>WebPngs.cs`, ephemeral): copy `out/*.png` → `Assets/_Game/Sprites/UI/<Modal>/`; import as Sprite (`alphaIsTransparency`, `Uncompressed`, `Clamp`, `Bilinear`, no mipmaps). Then `PrefabUtility.LoadPrefabContents` → assign sprites (`Image.type=Simple`, `color=white`, `preserveAspect=false`), size/position each RectTransform (anchor+pivot 0.5, y-up from card center), set `Button.targetGraphic`, **deactivate every static live child**: `Text`, `Label`, `Content`, `Icon`, `Border`, plus badge/title glyph TMPs — the #1 bug is duplicated text from a live TMP showing through the baked PNG. Leave dynamic TMPs (scores/counts) active and positioned. `SaveAsPrefabAsset` → `UnloadPrefabContents` → `AssetDatabase.Refresh`.
6. **Verify:** run via `run_script`; recompile; `console_status` 0 errors; `eval` confirms each Image.sprite + button `interactable/targetGraphic` + dynamic TMPs still active; check both the prefab asset AND any live scene instance (changes should propagate unless overridden).

## Gotchas
- Button labels are usually a child named `Text` (not `Content`) — deactivate `Text` too or text doubles.
- `Texture2D.GetPixels` fails on non-readable imports — do structure-only verification.
- Reuse `capture.html`/`capture.mjs` per modal (new ids); keep output in `out/`.
- Existing files to template from: `AgentScripts/webextract/capture.{html,mjs}`, `AgentScripts/AssignPauseWebPngs.cs`.

## Full description (for search)
Reproduce a web-app UI screen/modal in a Unity UGUI prefab by rendering the exact web markup in headless Chrome, exporting each element as a transparent PNG, and assigning those sprites to the matching Unity Image/Button components while keeping dynamic text and interactivity live.
