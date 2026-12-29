---
name: asset-approval-review
description: "Before and after page for approving assets."
---

# Asset Approval Review Pattern (`asset-approval-review`)

Use this skill whenever generating or upgrading game assets (icons, UI textures, portraits, sprites, landmarks) where visual quality must be inspected and verified by the user before making changes to the project.

## Core Rules & Invariants

1. **Zero Unprompted In-Game Overwrites**:
   - Never replace or overwrite assets directly inside game project folders during generation.
   - All newly generated proposals must first go to an isolated staging directory (e.g. `_Staging/` or `Showcases/Icon_Proposals/Staging/`).
2. **Easy PNG Alpha Extraction**:
   - Generate icon and sprite proposals on a flat solid chroma background (such as pure magenta `#FF00FF`), without gradients, lighting halos, or cast shadows on the background.
3. **No Native `window.alert()` Popups**:
   - All notifications and confirmations must use in-HTML UI elements (in-page toast banners with CSS animations or in-page modal overlays).
4. **Immediate Tactile Toggle Feedback**:
   - Buttons must clearly react to clicks with distinct active states:
     - **Approve**: Bright glowing green border and active button styling (`#22c55e`).
     - **Reject**: Bright glowing red border and active button styling (`#ef4444`).
     - **Hold**: Slate resting styling (`#475569`).
5. **Live Actionable Directives**:
   - The review HTML must include a live-updating textarea compiling exact patch instructions for approved items, preserving originals into backup folders (e.g. `_Backup_vX.Y.Z/`), and explicitly tagging rejected items.
6. **Non-Destructive Backups**:
   - When executing approved patches, always copy the original file to a versioned backup folder prior to replacing.

---

## Workflow Steps

### Step 1: Identify Current In-Engine Assets
- Always inspect the actual active prefabs, scenes, or code to identify the true in-game files currently bound (avoid guessing by filename alone).

### Step 2: Generate Proposals to Staging
- Dispatch generation (e.g., via `/mf-bei` or image tools) using solid chroma backdrops (`#FF00FF`).
- Save the results into the staging folder using standardized keys (e.g. `tool_erase_eraser.png`).

### Step 3: Pre-Clean Alpha & Launch Review HTML with Dual Toggles
- Clean the transparency from the staged chroma proposals before presenting (e.g. into `Staging/Cleaned/`).
- **MANDATORY Alpha Extraction Standard**:
  - Never rely on simple distance thresholding alone, which always leaves anti-aliased chromatic fringing (e.g. purple/magenta rim).
  - Always execute:
    1. **Dual Detection**: HSV hue mask (`[130..175]`) + BGR Euclidean color distance to chroma (`< 140`).
    2. **Background Mask Dilation**: Dilate background mask by 2-3px (`cv2.morphologyEx` or `cv2.dilate` with $5 \times 5$ ellipse kernel) into the anti-aliased edge to cleanly peel edge halos.
    3. **Hollow Cavity Invariant**: Ensure interior holes (e.g. key loops, timer rings, sword hilt guards) are identified as background and hollowed out.
    4. **Color De-spill Pass**: On all remaining visible foreground pixels, test for elevated chromatic spill (e.g. $R > G \times 1.15$ and $B > G \times 1.15$). Clamp or neutralize the spill channel so zero purple/chroma tint bleeds through.
    5. **Automated Zero-Fringe Assertion**: Run a script asserting that zero pixels have residual chroma distance $< 150$ or elevated fringe ratios before presenting to the user.
- Generate an interactive comparison HTML page using `template/approval_review_template.html`.
- Equip each proposed preview card with interactive **`[1: RAW]`** and **`[2: CLEAN]`** toggle buttons:
  - **`1: RAW`**: Displays the raw unedited output on the solid chroma background (`#FF00FF`).
  - **`2: CLEAN`**: Displays the extracted transparent PNG on a dark checkerboard background (`#0f172a` tiles) to immediately audit edge contour quality and cutout fidelity before approval.
- Automatically launch the file in the user's browser (e.g. `Start-Process "brave.exe" -ArgumentList ...`).

### Step 4: Ingest Directive & Execute Patches
- When the user pastes the generated directive:
  1. Archive original assets to `_Backup_vX.Y.Z/`.
  2. Verify source files pass the automated zero-chroma-fringe check.
  3. Overwrite target in-game assets.
  4. Trigger `AssetDatabase.Refresh()` in Unity.

### Step 5: Post-Extraction Audit Sheet (Transparency & Fringe Inspection)
- Generate a comprehensive single-image audit sheet (e.g. `EXTRACTED_TRANSPARENT_ICONS_AUDIT_SHEET.png`) displaying each extracted asset against 3 distinct verification backgrounds side-by-side:
  1. **Alpha Checkerboard**: Verifies true 100% transparency cutout.
  2. **Dark In-Game UI Backdrop (e.g. `#0f172a`)**: Verifies in-engine gameplay contrast and color depth.
  3. **Crisp Pure White Backdrop (`#FFFFFF`)**: Crucial for detecting unwanted chroma fringes (magenta halo, dark halos, or pixel bleeding).
- Programmatically verify that every asset in the audit has zero residual fringe pixels before concluding.
- Open the audit sheet in the browser (`brave.exe`) for human verification.

## Full description (for search)
Interactive HTML Before/After visual review pattern with in-page modals, tactile state feedback, and live agent directive generator for approving generated assets before replacement.
