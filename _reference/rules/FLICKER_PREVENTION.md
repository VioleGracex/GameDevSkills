# Flicker prevention: thin lines and shadow edges that crawl while the camera moves

Every game, from the first playable build. It came from a Parsewave rejection: DeadboltMotel, moderator round 3 (14 Dec 2026), "long distance all houses door window border are flickering" and "road wire shadow also flickering". Fixed in commit 6096357.

The flicker was in how the picture was drawn, not in the models:
- **Borders thinner than a pixel.** The dark border lines were a comic-ink post-process that draws a line wherever depth jumps. From 25–35 m a door frame or window bar is less than one pixel wide, so each frame a pixel was "line" one moment and "wall" the next, and the line broke into crawling dots.
- **No memory between frames.** FXAA smooths each frame on its own and cannot hold a half-pixel line steady.
- **Shadow maps that changed size.** Unreal sized each spotlight's shadow texture by how big the light looked on screen. Walking or turning changed that size, so every shadow edge was redrawn at a new size and swam.
- **Why it slipped through.** Every flicker check we had used a still camera, and with FXAA a still camera looks clean.

## 0. Why flicker happens: the causes (person's list, 16 Dec; the person has a flicker-detect script)
Flicker is a pixel that changes from one frame to the next even though nothing really changed. Find which cause it is before fixing anything.
1. **Camera pan.** Edges flicker when the camera pans: a still camera looks clean, but each step of a pan slides every edge across the pixel grid by a fraction of a pixel, so edges a pixel or two wide switch pixels every frame. Fast pans also make TSR throw away its history, so edges look rough for a few frames. Fix: TSR with flicker reduction on, edges and outlines at least 2 px wide, look turns eased with no snaps (`CAMERA_TRANSITIONS.md`). Always judge flicker during a pan (`_tools/shimmer/pan_flicker.py`), never from a still.
2. **Moving shadows or textures.** Shadow maps that resize or follow the camera move shadow edges a little every frame. Panning UVs and fine high-contrast textures with no mips do the same. Fix: fixed shadow-map sizes, mips on, no tiny fine texture detail at distance.
3. **Outlines thinner than 2 px.** An edge or ink line below about 2 px on screen lands on a different pixel each frame, so it breaks into crawling dots. Fix: fade outlines out with distance and draw them only when close (limit outline drawing on far objects until you get closer); width is at least 2 px wherever they are drawn.
4. **Depth fighting and clipping.** Two surfaces at almost the same depth take turns winning (decals, trims, stacked planes, a prop pushed into a wall). Fix: at least 2 cm apart, decals 0.5–1 cm off the wall, `zfight_check.py`.
5. **Thin geometry at distance.** Wires, rails, window bars and fences thinner than a pixel. Fix: thicker or fade with distance, mesh LODs that drop them, TSR.
6. **No frame history.** FXAA or no AA works on each frame alone. Fix: TSR, sharpen 0.
7. **Specular sparkle.** Shiny, low-roughness surfaces with a bumpy normal map, and SSR on flat glossy floors. Fix: roughness at least 0.3 on detailed surfaces, normal maps with mips, SSR off on glossy floors.
8. **Light flicker.** Lights that pulse faster than 5 times a second, or lights that keep switching their shadows on and off at the edge of the shadowed-light limit. Fix: at most 6 shadowed lights, slow pulses.
9. **LOD and fade popping.** A mesh switching LOD, or a dither fade, near the camera. Fix: wider LOD screen sizes, dither fades eased over 0.25 s.
10. **Moiré.** Repeating patterns (bricks, grilles, stripes) beating against the pixel grid. Fix: mips, bigger pattern scale, or less contrast at distance.
11. **Tearing.** Vsync off, so the screen shows two frames at once. A recording never shows it. See `FRAME_PACING.md`.

## 1. Default settings for every new game (`Config/DefaultEngine.ini`, `[/Script/Engine.RendererSettings]`)
```ini
r.AntiAliasingMethod=4                 ; TSR: blends sub-pixel jittered frames, so thin lines and ink stay solid
r.TSR.History.ScreenPercentage=200     ; more history detail for far thin edges
r.TSR.ShadingRejection.Flickering=1    ; TSR damps shading that flips frame to frame
r.Tonemapper.Sharpen=0                 ; sharpen on TSR re-creates crawl on thin lines and foliage
r.Shadow.MaxResolution=2048            ; pinned shadow-map size: a shadow changes only when its light does
r.Shadow.MinResolution=2048
r.Shadow.MaxCSMResolution=4096
r.Shadow.CSM.MaxCascades=4
r.Shadow.RadiusThreshold=0.01
```
- **FXAA is not the default any more.** Use it only when a measured pan test (section 4) shows TSR ghosting worse than FXAA crawl in that game, and write the numbers in the README.
- **Post-process line or edge effects** (ink, outlines, edge glow) go at a blendable location before TSR (`BL_SceneColorBeforeDOF` or earlier), so TSR smooths them. A line effect after tonemapping is drawn fresh every frame and crawls whatever the anti-aliasing.
- **No depth reads after tonemapping** (SixChargesOfPowder S-63, 15 Dec): the depth buffer is never anti-aliased and jitters by a sub-pixel every frame under TSR. A sky mask, fog or edge term built from depth in an after-tonemap pass flips every silhouette against the sky frame to frame. Do depth-based work before TSR; after it, only a soft multi-tap mask with a small weight.
- **Depth edges by 2nd difference** (`|d(+e) + d(-e) - 2 d0|`), never the 1st: flat planks and ground at a grazing angle have a big 1st difference and draw crawling lines on every seam. Normal-based lines fade out by about 10 m.
- **Value bands / posterise steps** are a hard edge too: put them before TSR.

## 2. Thin things in the world
- **Width on screen.** Anything that must read as a line (frame, rail, mullion, wire, pole, antenna) is at least 1.5–2 px wide at the farthest distance the play camera sees it. Check the width at that distance before modelling, not after.
- **When a part can't be that wide** (the person said "don't change the structure"), fade it out with distance instead of letting it crawl. Ink and outline effects fade out between about 18 and 32 m: an ink line that is half a pixel wide always flickers.
- **High or thin parts cast no shadow:** wires, cables, antennas, chain-link and thin railings far from the floor (`SetCastShadow(false)`). Their shadow is one thin line on the ground, and it crawls.
- **Thin textured stripes** (planks, siding, bricks) have mips and at least 1/40 of the texture width per stroke (see the Shimmer line in CLAUDE.md). Printed or UI textures that are never-stream still keep mips.
- **Same-depth faces** are a separate cause: follow the `depth-fighting` skill (2 cm apart, decals with SortOrder).

## 2b. Small props and outlines
- **Parts thick enough to ink.** Any part of a prop that can stand against the background (handles, posts, bails, straps, antennas) is at least 1 cm thick at game scale, so its ink outline stays at least 2 px wide at play distance. The DeadboltMotel tins had posts and bails at 6–8 mm and were thickened.
- **One outline round the whole shape,** 2 to 4 px at 1080p, never a line on each bevel or face: `ART_STYLE.md`, "Outlines". Two thin lines side by side crawl, and a step right at the ink threshold breaks into dashes.
- **Small proud details are fine.** Bands, plates and seams under about 1 cm proud of a surface draw no ink line: the depth step is under the ink threshold.

## 2c. Details planned for their viewing distance (person's rule, 18 Dec)
Before placing any small detail, wall, trim, panel or texture, write down the nearest and farthest distance the player sees it from, then build for both:
- **Sharp, never stretched:** texel density from the nearest view (about 5-10 texels per cm for things within 2 m, 1-2 per cm for walls); UV stretch under 2:1; no single texture spread across a large face (tile it or add a detail layer).
- **Thin parts:** at least 1.5 px wide at the farthest view (lead came, rails, frames, cables); thinner ones get thicker, fade out with distance, or are baked into the texture.
- **Layers never share a plane:** glass panes and their lead, decals, trims and overlapping cards sit at least 2 cm apart (decals 0.5-1 cm off walls) or are merged into one mesh; pieces of one window are one mesh, never overlapping cards (LeadboundVigil 18 Dec: overlapping glass pieces in one plane).
- **Check:** a slow camera pan past it at the nearest and farthest view (`pan_flicker.py`) plus one full-size still at the nearest view.

## 3. Lights and shadows
- **Never change a shadowed light's size, cone or attenuation every frame.** Animate colour or intensity slowly (under 5 cycles a second), never the shape.
- **Keep the sun and moon still in Tick.** A rotating sun moves every shadow texel (depth-fighting skill).
- **Count shadowed spotlights.** About six at most; check the shadow edges of each one in the pan test.

## 4. The check: a camera pan, not a still camera
Run it once at the proof scene (review stop 1), and again on any scene with thin far detail before review stop 2.
1. **Shot list.** A free camera at the real play distance from the busiest far detail (houses, fences, wires), at the play FOV. Let the lights settle first (a wait of about 9 s). Then turn the camera smoothly and capture 30 **consecutive** frames: `camspin 1.8` (deg/s, which is 0.06° a frame at 30 fps), then `burst p 30 0.0333`. DeadboltMotel's `_work/cams/r3_h.txt` is the template, and `camspin` is in `DMGameMode.cpp` (copy it).
   - **Never** set `cam` once per frame with a `burst` after each: each such shot is about 20 game frames apart, so TSR settles in between and you are testing a still camera. Check it: the measured rate must equal the planned turn per frame (1.46 px at fov 50 and 1280 px wide).
2. **Measure:**
   ```
   python D:/UnrealProjects/_tools/shimmer/pan_flicker.py <frames_dir> --glob "p*_00.png" --box x0 y0 x1 y1 --out heat.jpg
   ```
   The box covers the far detail and stays clear of the HUD.
   - **FAIL** above 2% of pixels popping (the DeadboltMotel FXAA build: 2.8%).
   - **WARN** from 1% to 2%. **PASS** below 1% (the TSR build in true motion: 0.75%).
   - The box must hold only things that stand still. Spinning or bobbing pickups and characters move by themselves, and fine ground grain (sand, gravel) over-counts from the sub-pixel realign. Judge those by eye from the 4-frame strip instead. Look at the heat map: magenta on the borders is real flicker, while a faint even speckle comes from the measurement itself.
   - Use `--compare <old_dir>` to show a fix as a measured drop.
3. **Eyes.** Crop one far door or window over 4 consecutive frames, scaled up 3x with nearest-neighbour. Lines must stay solid and the same in every frame: no dots, gaps, or lines that come and go.
4. **Still-camera check too:** `_tools/shimmer/shimmer_scan.py` on a held shot. It catches texture shimmer, which the pan test can miss.

## 5. When someone reports flicker
1. Find which cause it is from the frames, and confirm it with the views in section 6:
   - lines crawl only while moving: section 1 or 2;
   - shadow edges swim: section 3;
   - two surfaces fight even when still: the depth-fighting skill;
   - the whole screen pulses: a light or post-process animated in Tick.
2. Fix the settings first; they change no structure. Then fade or unshadow thin parts. Change geometry only with the person's yes.
3. Prove it with `pan_flicker.py --compare` (old vs new), plus the 4-frame crop strip in the game's `Review/` folder.

## 6. Find the cause with the engine's own views (18 Dec; every command checked in the UE 5.8 source)
Change no setting until one of these views, or a one-setting before/after, has named the cause. Fix the smallest thing, then repeat the same camera move.

| What you see | Look with | Usual cause | Fix |
|---|---|---|---|
| Lines or far detail crawl | `r.TSR.Visualize 7` (flicker damping working), `2` (history thrown away), `15` (thin geometry found) | Detail under a pixel | Sections 1 and 2; then try `r.TSR.ThinGeometryDetection 1` |
| Trail or smear behind something that moves | `show VisualizeMotionBlur` (motion vectors), `show VisualizeReprojection` | Opaque surface with missing or wrong motion vectors | Animated surface: tick Has Pixel Animation (6a). Never hide it with sharpening |
| Surfaces swap as the camera moves, also with AA off | `r.AntiAliasingMethod 0` for one shot | Depth fighting | `depth-fighting` skill: geometry, never AA |
| Dark speckle or stripes on lit faces | Turn that light's shadow off for one shot | Shadow bias too low (acne) | Raise that light's Shadow Bias or Slope Bias a little |
| Shadow detached from the feet | Same | Shadow bias too high | Lower it; check acne has not come back |
| Dirty patches in corners of flat walls | `show AmbientOcclusion` | AO radius or strength | Lower AO intensity or radius |
| Stepped bands on a smooth wall or sky | Compare with the base colour view | Too few colour steps, or a stretched gradient | Tiny painted variation in the texture; never animated grain |
| Glass or effects swap order or smear | `r.Translucency.Velocity 0` for one shot | Overlapping see-through layers | Fewer layers, masked where possible, set the sort order |

- **Thin geometry detection is a test, not a default.** It is off in 5.8 unless Nanite foliage is on, and costs extra GPU passes. It helps wires, foliage cards and silhouettes; it does not help normal-map detail or dense parallel bars. Keep it only with a measured drop in `pan_flicker.py` and no new trails. If fog or ordinary surfaces start to trail, set `r.TSR.ThinGeometryDetection.Coverage.ShadingRange 1` (foliage and hair only).
- **Put diagnostic commands back.** None of them ships in an .ini.

### 6a. Animated surfaces
Any opaque or masked material whose picture moves by itself (scrolling water, lava, screens, conveyor belts, flowing patterns) sets `m.set_editor_property("has_pixel_animation", True)`. Otherwise TSR takes the movement for flicker and smears it. Leave it off still materials: there it only removes the flicker damping. `material_lint.py` warns about a script that uses a Panner or Time node and never sets it.

### 6b. Flat and stylised surfaces
- **Say what flat means first,** per surface, in `art_style.md`: one even colour, light in bands, or painted texture. "Flat" never means an untextured grey-box look.
- **A large flat face has real flat normals:** hard edges or weighted normals on bevels, and no normal map unless the style needs one. A soft gradient across a flat wall is nearly always smoothed normals.
- **Patterns live on the surface.** Hatching, halftone and paper grain use UVs or world position, never screen position (it slides). To keep dots one size on screen at any distance, use surface-stable dithering: dots stay stuck to the surface and only thin out as it gets smaller (Runevision, https://runevision.com/tech/dither3d). Its code is MPL 2.0: learn the method or keep the licence and credit.
- **Light bands have a soft edge** about 2 px wide (`fwidth`), so the band border does not crawl.
- **Bumpy shiny surfaces get rougher with distance.** On the roughness or packed texture, set Composite Texture to its normal map and the mode to the channel that holds roughness (for example `CTM_NormalRoughnessToGreen`). This stops far highlights sparkling.

### 6c. Camera moves to test
A sideways pan misses some faults. At the proof scene run all four, about 2 s each, in the busiest view:
1. Sideways pan: `pan_flicker.py`.
2. Up and down tilt: `pan_flicker.py --axis y`. Stairs, shelves and horizontal trims crawl only here.
3. Walk forward and back: by eye. Look for texture, LOD and shadow steps popping.
4. The hero crossing in front of the busiest background: by eye. Look for a trail behind them.

### 6d. Advice we looked at and do not follow
- **Rendering below 100% or using DLSS/FSR/XeSS:** we have the GPU room at 1080p, and lower resolution adds flicker.
- **MSAA and the Forward Renderer:** it smooths only polygon edges and our looks rely on the Deferred Renderer.
- **Extra sharpening everywhere:** crawl on far lines. If a game looks soft, sharpen near surfaces only (better near textures, material detail), then use light and darker areas for contrast.

Sources: UE 5.8 `TemporalSuperResolution.cpp`, `Material.h` and `TextureDefines.h` on this PC; Epic's [Temporal Super Resolution](https://dev.epicgames.com/documentation/unreal-engine/temporal-super-resolution-in-unreal-engine) and [Thin Geometry Detection](https://dev.epicgames.com/documentation/en-us/unreal-engine/thin-geometry-detection-with-temporal-super-resolution) pages (written for 5.9, used only where 5.8 agrees).
