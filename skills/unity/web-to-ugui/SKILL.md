---
name: web-to-ugui
description: "Web UI design into Unity UGUI prefabs."
---

# Web-to-UGUI Extraction Pipeline

This skill converts web-based UI (React, Tailwind CSS, SVG/Lucide icons) into 1:1 pixel-perfect, fully modular Unity UGUI prefabs with independent background graphics, vector icons, and localized TextMeshPro text.

---

## Core Extraction & Assembly Architecture

### 1. Web Extraction Without Text & Icons
When extracting UI background elements from web components via Puppeteer (`capture.html` / `capture.mjs`):
- **ALWAYS strip out child text and icon tags** from container elements in `capture.html` before screenshotting.
- Puppeteer captures the **exact visual web background cutout** (including Tailwind gradients, rounded corners, borders, shadows, and web color themes) **WITHOUT text or icons painted into the PNG pixels**.

### 2. Independent 3-Layer Component Structure
Every UI component (Button, Card, Badge, Keybind Box) in Unity MUST be assembled into three independent, decoupled layers:

```
[UI Component GameObject]
├── 1. Background Layer (Image)  --> Uses exact extracted Web background PNG (Simple/Sliced, Color = White)
├── 2. Icon Layer (Image Child)   --> Standalone "Icon" object (preserveAspect = true ALWAYS)
└── 3. Text Layer (TMP Child)     --> Standalone "Text" object (TextMeshProUGUI, localized, crisp)
```

- **Layer 1: Background (`Image`)**
  - Uses the clean web-extracted background sprite (`settings_mode_craft_active.png`, `settings_lang_en.png`, `settings_btn_save.png`, `settings_card_bg.png`).
  - `Image.color = Color.white` (retains exact web rendering).
- **Layer 2: Icon (Independent `Image` Child - Optional)**
  - Standalone child GameObject `Icon`.
  - Uses clean vector/Lucide icon sprites (`icon_hammer.png`, `icon_story.png`).
  - **`Image.preserveAspect = true` ALWAYS**.
- **Layer 3: Text (Independent `TMPro.TextMeshProUGUI` Child)**
  - Standalone child GameObject `Text`.
  - Uses TextMeshPro (`TextMeshProUGUI`) with project font assets (`Cinzel-Bold SDF`, `Inter-Regular SDF`).
  - Supports dynamic text formatting, high-DPI rendering, and localization.

---

## Standard Workflow

### Step 1: Prepare Clean `capture.html`
In `AgentScripts/webextract/<view_name>/capture.html`:
- Include Tailwind CSS CDN & fonts.
- Define container elements (`<div id="elementId">`) matching exact web CSS classes.
- Keep background elements **empty** (no text or icon child tags inside) so Puppeteer captures a pure visual background cutout.

### Step 2: Run Puppeteer Screenshot Script
Run `node capture.mjs`:
- Uses `puppeteer-core` with `deviceScaleFactor: 2` (supersampled crispness).
- Takes transparent cutouts (`omitBackground: true`) of all element containers.
- Copies extracted PNGs into `Assets/_Game/Sprites/UI/<ViewName>/`.

### Step 3: Configure Unity Importers
Run a C# script via `eval`:
- Set `TextureImporter.textureType = TextureImporterType.Sprite`.
- Set `alphaIsTransparency = true`.

### Step 4: Wire to Prefab via C# Script
Run an Editor script to assemble the target prefab:
1. Assign clean extracted web background sprites to `Image` components (`Color.white`).
2. Attach independent `Image` child objects for icons with `preserveAspect = true`.
3. Attach independent `TextMeshProUGUI` child objects for text labels.
4. Set Layout Group rules (`Child Force Expand: Height = OFF`) and `ContentSizeFitter`.

---

## Rules & Constraints
- **Zero Baked Text**: Never import PNGs that have text or icons painted into the image pixels.
- **Preserve Aspect Ratio**: All non-sliced icon sprites MUST have `preserveAspect = true`.
- **Reference Resolution Scale Factor**: Always check the target Unity `CanvasScaler` reference resolution before wiring RectTransforms. If the web/HTML preview was designed at 1280×720 and Unity uses 1920×1080, multiply all widths, heights, margins, and font sizes by `1.50x` (`ScaleFactor = CanvasScaler.referenceResolution.x / Mockup.Width`). Verify modal aspect ratio matches web 1-to-1.
- **9-Slice Border Safety Limits**: When setting `TextureImporter.spriteBorder`, ensure `Top + Bottom < TargetHeight` and `Left + Right < TargetWidth`. Oversized slice borders distort rounded corners into crushed oblong wedges. Keep slice borders at or below 35%–40% of the target element's rendered height (e.g. `{16, 16, 16, 16}` for 44 px buttons).
- **Keep Buttons Interactive**: Maintain `Button` components and target graphics.
- **Senior Unity Rules**: No runtime `GameObject.Find`, cache components, serialize Inspector references.

## Full description (for search)
Converts React/Tailwind/HTML web UI designs into pixel-perfect, fully modular Unity UGUI Prefabs. Extracts clean web background cutouts (without baked text or icons) using Puppeteer, imports them as high-quality Sprites, and wires them into 3-layer modular UGUI prefabs with independent icon layers and localized TextMeshPro text.
