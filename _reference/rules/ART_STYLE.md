# Art style follows the idea's JSON (person's rule, 14 Dec)

> New projects: use the design brief in the README wherever this file says `idea.json`, and any style the person likes. Moderator steps are for the games in `_reference/parsewave/games.txt`.

Moderators have rejected several games for the same reason: the game didn't look like the art style the claimed idea named. For example, False Relief's brief said "risograph duotone grain in ice blue and signal orange", but the level read as "flat shaded grey stone".
The idea's JSON is the contract for the look, just as it is for the mechanics. Concept art, materials, lighting, post-process and UI are all checked against it at four points: before concept art, after concept art, at the first in-game frame, and at both review stops.

## 0. Research the style in shipped games first (person's rule, 15 Dec)

Before writing the style sheet, and before adding any screen filter, post-process or shader for the style, research how real shipped games with this art style get their look. Never assume that a full-screen filter is the answer: False Relief's risograph grain overlay read as "noise on camera", and its lava shader read as a "flat image".
1. Find 3 to 5 shipped games (or art-directed demos) in this style. Use web search, developer talks and blogs, GDC and 80.lv breakdowns, and press shots.
2. For each one, write down in `Docs/art_style.md` under **Reference games** how the look is made: which part comes from textures and modelling (painted maps, vertex colour, baked light, geometry), which from lighting, which from materials, and which (if any) from post-process. Add the source link.
3. Copy the methods that ship, in the order the references rely on them: usually texture and model first, then lighting, then material, with post-process last and light-handed. A screen-wide filter is allowed only when the reference games use one, and it must stay stable in motion (see the flicker and motion-sparkle rules).
4. Write down what the references *avoid*. That goes into the banned looks.
Heckle the Oracle (15 Dec): a whole-screen Kuwahara filter plus shading steps made watercolour look like a blocky PS1 game. Real watercolour games put the look in painted wash textures with pooled edges and paper grain, soft low-contrast light with cool shadows, and keep only light paper grain, edge darkening and lines on screen.
The style sheet is not done until this section exists. A style choice with no reference game behind it is a guess.

Pool ideas name these fields differently: `art_style` = `layers.art`, `visual_description` = `look`, `color_palette` = `details.palette`, `fonts` = `details.fonts`, `level` = `details.level`, `setting`/`mood` = `layers.setting`/`layers.mood`. Copy whichever the idea has.

## 1. Write the style sheet first (before any concept art or material)

Create `<Game>/Docs/art_style.md` from `<Game>/Docs/idea.json`. Copy these fields word for word; never paraphrase them:

| JSON field | What it decides |
|---|---|
| `art_style` | the rendering technique (risograph, cel, low-poly, claymation, watercolour, pixel, ...) |
| `visual_description` | the signature effects: every noun and adjective in it is a requirement |
| `color_palette` | the only main colours allowed |
| `fonts` | title and UI fonts and their use |
| `setting`, `mood`, `level` | materials, light direction and time of day |

Then add the following, in your own words:

1. **Palette as hex values.** Give one hex value per palette word, and say which surfaces use each colour: ground, walls, hero, hazards, UI, sky. The hero and hazards use the accent colours. Grey or neutral is allowed only where the JSON names it (for example "dark slate").
2. **Signature list.** List each concrete effect named in `visual_description`, how it will be made in UE 5.8, and how a viewer sees it in a 1080p frame. Example for risograph: grain overprint (screen-space-stable paper grain on every surface), two-ink duotone (scene luminance mapped to two inks over a paper white), misregistration (ink layers offset 1 to 3 px, made in the material and not as a post-process copy of the scene: see the motion-sparkle rule), and a matte print-stock texture.
3. **Banned looks.** Write down what this style is *not*. Default bans: flat untextured shading, plain grey stone, default UE lighting with no grade, photoreal PBR when the style is graphic, and any colour family not in the palette.
4. **Three pass/fail lines** that a stranger can judge from one frame. Example: "Every surface shows visible print grain at 1080p"; "Every palette colour covers at least 3% of the frame"; "No large area reads as neutral grey".

## 2. Verify concept art before using it

Every concept image (from mf-bei or Gemini) is scored against the style sheet before anyone builds from it:
- Does every palette colour appear, and does no other colour family dominate?
- Is every signature effect visible (grain, duotone, outline, toon steps, ...)?
- Is there nothing from the banned list?
- Is the perspective, HUD and camera what the JSON says?

If any line fails, regenerate. Put the style sheet's exact words in the prompt: `art_style` + `visual_description` + the palette with its hex values.
Never pick an image because it looks nice while it misses the style. Record the score next to the image's entry in `<Game>/Concept/prompts.md`, for example `style: PASS 4/4` or `FAIL: no grain`.
Concept images are only a reference for look, composition and palette. The game must then reach the same style.

## 3. Build the style into the game from the first proof scene

- **Materials and post-process carry the signature.** Grain, duotone, outlines and toon steps go in the shared master material and the post-process, so every surface gets them, including the kit, props, terrain and sky. The style must never depend on hand-painted textures for single assets.
- **Colours are applied, not hoped for.** Use the palette hex values directly in the material parameters, the light colours and the grade. A neutral sun on grey meshes will never read as duotone.
- **UI** uses the JSON fonts and palette (see `UI_RULES.md`).
- **Flicker and sparkle rules still apply.** Grain must be stable in screen space or world space, never hash noise that crawls. Misregistration comes from material offsets, never from a ghost copy of the scene. Check with `FLICKER_PREVENTION.md` and `material_lint.py`.

## 4. Verify in game: style check at the proof scene and at both review stops

From real play-camera frames at 1080p: the brightest frame, the darkest frame and one mid-run frame.
1. **Side by side:** put the frame next to the approved concept image and the style sheet's three pass/fail lines. Judge strictly, as a moderator who has only read the JSON.
2. **Palette measurement:** run `python D:/UnrealProjects/_tools/palette_check.py <frame.png> "#hex1,#hex2,..."` with the style sheet's hex colours. It passes only when all three hold:
   - **Every palette colour is used:** each colour is the nearest match for at least 3% of the pixels. This is the line that fails a game that shows only one ink. False Relief's rejected 0:40 frame had 0% signal orange.
   - **The frame stays on the palette:** at least 85% of pixels are within ΔE 15 of a palette colour, a blend of two palette colours, or an overprint, where two inks printed on top of each other multiply.
   - **Little flat grey:** neutral grey below saturation 0.08 covers under 15% of the frame, unless the JSON names a grey.

   The script is small, so copy it to the other PC along with this file.
3. **Signature visible:** zoom to 100% on a wall, the ground and the hero. Each signature effect must be visible at 1080p, and it must also survive the video's compression. Grain finer than about 2 px disappears in H.264, so make it coarser.
4. **Every section:** check one frame per section. The style holds everywhere, not only in the proof scene. A moderator's "fix all similar" means every level, prop, effect and menu.

Report the result in the review-stop notes as one line: `Art style vs idea.json: PASS (on-palette 91%, grey 6%, grain/duotone/misregister visible)`, or say what failed.

## 5. On moderator art-style feedback

Re-read `art_style`, `visual_description` and `color_palette`. Fix the cause in the shared materials and post-process, not per asset. Re-check every section with part 4, then re-record.

## Outlines: one line round the whole shape (person's rule, 23 Dec)
For every style with ink lines or outlines. An object made of many faces (steps, bevels, carvings, bricks, armour plates, stairs) gets **one outline round its silhouette**, never a thin line on each edge.
- **Silhouette first.** Draw where the object ends against something else: another object, the background, or the wall a carving stands on. A bevel, a rounded corner, a flat facet or a mesh triangle edge draws nothing.
- **A bevel never makes two lines.** A side face or bevel narrower than about 12 px on screen shows as part of the one outline, not as a strip between two parallel lines.
- **Inside lines are few and chosen:** only those an artist would draw to explain the form (a fold, a mouth, a joint between two parts). They are thinner than the outline, and go first with distance.
- **Width at 1080p:** 3 px close up, never under 2 px wherever it is drawn, never over 4 px. It also never takes more than about an eighth of the part's own width on screen, so small things don't turn into black blobs. When 2 px is already too much for a part, fade its line out; never draw it thinner.
- **Unbroken.** A line that turns into dashes or dots at some distance fails. It means the depth or angle step sits right at the threshold.
- **How to build it:**
  - Object against object: depth steps, plus an ID per object or part (custom stencil, or an ID in a spare material channel). The ID keeps the line whole where the depth step is small.
  - Angle (normal) edges: off for bevels. Compare across a wider gap than the bevel, or mark in the material which parts may draw inside lines.
  - Low carvings and trims standing under about 10 cm from a wall: don't leave them to the screen effect. Paint the outline into the model, as an ink-coloured side and rim, so it is one steady shape at every distance.
- **Check:** stills of the busiest carving or prop at 2 m, at play distance and at the farthest view, plus 8 frames of a slow pan. Count the lines across one edge: exactly one. `QA`: any double line, dash or crawling dot is a fail.

## Style translation table (starting points, UE 5.8, no Lumen)

| `art_style` | Signature to build | Common miss |
|---|---|---|
| Risograph & duotone | post-process: luminance mapped to 2 inks over paper white, coarse stable grain (2 to 4 px), halftone or overprint where inks overlap, 1 to 3 px ink offset done in the material | ordinary lit scene with a grain overlay; grey stone |
| Cel / toon | 2 to 3 hard light steps, ink outlines round the silhouette (before TSR, faded with distance; see "Outlines"), flat bright fills | soft PBR gradients; a thin line on every bevel |
| Low-poly / flat | faceted normals, one flat colour per face, gradient sky | smooth normals, noisy textures |
| Claymation | soft subsurface-like warm light, thumbprint detail in colour maps, slightly rounded everything | hard edges, metallic shine |
| Watercolour / painterly | paper texture, edge darkening, pigment bleed in colour maps, desaturated shadows | photoreal textures |
| Pixel / retro | low internal resolution, point filter, limited palette, no AA blur | high-res sharp meshes with no limit on colours |
| Pastel / dreamy | high key (EV toward bright), low contrast, palette tints in fog and sky | saturated primaries, dark shadows |

For any other style, write the same three columns into the game's `art_style.md` before starting.
