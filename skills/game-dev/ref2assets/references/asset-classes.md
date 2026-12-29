# Asset Classes & Deconstruction Blueprint

Every visual reference deconstructs into 5 distinct asset classes. Each class has its own authoring method, resolution standard, and engine import configuration.

---

## 1. UI Containers & HUD Elements (Procedural 9-Slice)
*Authoring Method*: Procedural JavaScript 9-Slice Engine (`js_9slice_bridge.js` / UI Shape Studio).

- **Dialogue & Settings Panels**: Large rectangular or chamfered containers with 16–24px corner radii.
- **Buttons & Chips**: Compact pills or rounded rectangles (height 48–64px) with crisp outlines.
- **Progress / Health / Resource Bars**: Horizontal pills or beveled bars with inner fill containers.
- **Inventory & Skill Slots**: Square cards (64x64 or 80x80) with double borders or inset shadows.
- **Metadata**: Always exported with exact 9-slice borders calculated in `.meta`.

---

## 2. Character Part Sheets (Rig Cutouts)
*Authoring Method*: AI Image Generation + Connected Component Alpha Slicing (`slice.py`).

- **Deconstructed Body Parts**:
  - `Torso` (main body block)
  - `Head` (face and hair, neutral expression)
  - `UpperArm` & `Forearm` (near and far variants)
  - `UpperLeg` & `LowerLeg` (near and far variants)
  - `Hand` & `Held Weapon / Prop`
- **Gutter Rule**: Always prompt the generator for wide transparent gaps between pieces so `slice.py` cleanly separates components.
- **Edge Bleed**: Run `prep_texture.py --bleed 4` on every part.

---

## 3. Environment & Parallax Depth Bands
*Authoring Method*: AI Image Generation (Wide Aspect 16:9 or 21:9).

- **Sky / Void Layer**: Gradient or nebula backdrop (slowest parallax, 0.05x).
- **Far Silhouette**: Mountain peaks, city skylines, or distant trees (0.25x parallax).
- **Midground Architecture**: Ruins, arches, walls (0.60x parallax).
- **Near Framing Foreground**: Darkened, defocused silhouettes at screen borders (1.30x parallax).

---

## 4. Modular Terrain & Autotiles
*Authoring Method*: AI Texture Generation + Grid Extraction (`study.py tiles`).

- **Ground Strips & Walk Lips**: Horizontal modular pieces with a distinct, brightly lit walkable edge.
- **Platform Caps**: Left cap, middle tiling strip, right cap.
- **Wall Faces**: Front-facing facade tiles.

---

## 5. Props, Collectibles & Icons
*Authoring Method*: Hybrid (UI Shape Studio Icon Library + AI Detail).

- **World Props**: Street lamps, chests, trees, foliage, breakable pots.
- **Collectibles**: Coins, gems, keys, potions (distinct floating silhouettes).
- **Inventory Icons**: Crisp 32x32 to 64x64 icons representing items and skills.
