---
name: web-to-ugui-approval
description: "Web-to-UGUI with approval steps."
---

# Web to uGUI Patch Approval Pipeline (`web-to-ugui-approval`)

Use this skill whenever designing, overhauling, or upgrading game UI panels, menus, modals, and HUD screens in Unity using Web/HTML design prototypes and mockups.

---

## Core Rules & Invariants

1. **Strict 1-by-1 Execution**:
   - Never implement multiple panels simultaneously.
   - Always finish, audit, and obtain explicit user review for one panel or modal before advancing to the next.

2. **CanvasScaler Reference Ratio & Aspect Scale Invariant**:
   - Web mockups typically render at $1280 \times 720\text{ px}$.
   - Unity `CanvasScaler` in this project targets $1920 \times 1080\text{ px}$.
   - Calculate the exact canvas reference ratio:
     $$\text{ScaleFactor} = \frac{\text{CanvasScaler.referenceResolution.x}}{\text{Mockup.Width}} = \frac{1920}{1280} = 1.50\times$$
   - Scale ALL RectTransform sizes, anchored offsets, paddings, and font sizes by this factor so the relative screen coverage and aspect ratio match the approved design 1-to-1.

3. **9-Slice Border Geometry & Roundness Invariant**:
   - For sliced sprite borders (`TextureImporter.spriteBorder = Vector4(L, B, R, T)`):
     $$T + B < \text{Element.Height} \quad \text{and} \quad L + R < \text{Element.Width}$$
   - Slice borders must never meet or exceed rendered element dimensions, which causes Unity to compress and distort corner pixels into squished wedges.
   - Keep slice borders $\le 35\%\text{--}40\%$ of the minimum rendered dimension (e.g. `{18, 18, 18, 18}` for 68px buttons; `{16, 10, 16, 10}` for 32px pill badges).

4. **Zero Missing Glyphs (No Unicode Emojis / Fallback Squares)**:
   - Unity TextMeshPro SDF font atlases do not contain arbitrary Unicode symbols (e.g. `★`, `→`, `📜`, `👑`).
   - NEVER place raw Unicode emojis or symbols in TextMeshPro strings.
   - Always use genuine high-resolution sprite assets (e.g. `ic_star_gold.png`, `overwrite_icon_document.png`, `ic_arrow_gold.png`) with `Image.preserveAspect = true`.

5. **Explicit Inspector Serialized Wiring (Zero Runtime String Searches)**:
   - NEVER detect GameObjects or wire buttons by string name at runtime (`transform.Find`, `GameObject.Find`, or `GetComponentsInChildren`).
   - Connect all buttons, containers, and dynamic text fields via `[SerializeField]` fields on the controller component.
   - Persist references into the `.prefab` or scene instance using `UnityEditor.SerializedObject` and `SerializedProperty.objectReferenceValue`.

6. **Side-by-Side Visual Review Composite**:
   - NEVER declare an implementation finished without generating a 1-to-1 side-by-side visual comparison image:
     - Left: Approved Web Reference.
     - Right: Live Unity In-Engine Render (captured from Game View at identical scale).
   - Display a dimensional and styling comparison table (width, height, aspect ratio, fonts, gaps, padding).

---

## 5-Step Workflow

### Step 1: Interactive HTML Multi-Variant Showcase
- Author an interactive HTML showcase (e.g. `Assets/_Game/~docs/Showcases/<PanelName>_showcase.html`).
- Provide 2–3 distinct thematic variants (Variant A, Variant B, Variant C) with an interactive top switcher bar.
- Solicit user preference to pick the winning variant.

### Step 2: Automated Mathematical Dimension Extraction
- Use a headless Playwright script to measure exact bounding boxes, gaps, and styles directly from the approved variant:
  ```python
  box = await page.locator('#variant-a').bounding_box()
  # Measure relative X, Y, width, height, and gaps between all sequential elements
  ```
- Multiply all measurements by the $1.50\times$ scale factor to produce the exact target dimensions for Unity uGUI.

### Step 3: Asset Staging & 9-Slice Slicing
- Extract or generate required background frames, card panels, badges, and icons into:
  `Assets/_Game/Art/UI/Generated/<PanelName>/`
- Set `TextureImporter.textureType = TextureImporterType.Sprite`.
- Configure `TextureImporter.spriteBorder` adhering to the 9-slice invariant.

### Step 4: In-Engine uGUI Hierarchy & Serialized Wiring
- Build or update the UI hierarchy inside the prefab (`Assets/_Game/Data/Prefabs/UI/<PrefabName>.prefab`) and scene instance.
- Apply top-anchoring to sequential content items to maintain consistent vertical rhythm ($24\text{ px}$ to $32\text{ px}$).
- Set `raycastTarget = false` on all non-interactive text and icon overlays inside buttons so clicks are never blocked.
- Wire all `[SerializeField]` references using `SerializedObject`.
- Programmatically verify button click handlers (`btn.onClick.Invoke()`) to confirm zero null reference errors.

### Step 5: Side-by-Side Visual Audit & Approval Report
- Capture the live in-engine Game View using `capture_game_view`.
- Crop and composite both the Web reference and the Unity Game View into `Assets/_Game/~docs/Showcases/Audits/<PanelName>_comparison_side_by_side.png`.
- Output a comprehensive verification report with:
  1. Side-by-side composite image embed.
  2. Dimensional comparison checklist (Web vs. Unity).
  3. Spacing and padding rhythm verification.
  4. Inspector reference binding confirmation.
- Wait for user feedback and approval before advancing to the next panel in the roadmap.

## Full description (for search)
Interactive Web-to-uGUI design proposal, mathematical dimension extraction, 9-slice asset staging, in-engine implementation, and side-by-side visual approval review pipeline for Unity uGUI interfaces.
