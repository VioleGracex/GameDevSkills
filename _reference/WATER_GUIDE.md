# Water and sea: build it right the first time

Start here for any sea, lake, river or flood. Read this page, pick a recipe, copy the layers, then check the list at the end.
Detail and full code: `WATER_TECHNIQUES.md` (every game's shader), `SEA_TECHNIQUE_BarrowSun.md` (beach surf).

**Basis (13 Dec 2026):** code of the archived games in `F:\UnrealArchive`, plus real video frames of DeckOfDrownedStreets, DrownedVigil, PowderBelow and SkimmingForTheSpring. BarrowSun and FeatherDaedalusKept were read from code only: their drive was not connected.

## What the frames showed
| Game | Water | Verdict from real frames | Keep | Avoid |
|---|---|---|---|---|
| DeckOfDrownedStreets | Night flood | Best of the four: long, broken light streaks | Few large ripples; lamps and windows near the water to reflect | Fine ripples (sparkle) |
| SkimmingForTheSpring | Moonlit lake | Clean, readable, no moire | Ripples fade out when smaller than 4 px on screen; moon path; rings | One ripple size across the lake looks repetitive |
| DrownedVigil | Shallow flood | Believable dark water by the stone edge | Colour by water depth, soft shore edge | Bright patches of one tiled normal |
| PowderBelow | Open sea with ships | Weakest: grainy, the same everywhere; no foam line at the hulls in the frame | Swell in a ring-shaped grid | Fine noise without mid-size waves |

**Why seas failed:** one wave size, one colour, or nothing happening where water meets an object. All three read as a painted floor.

## The eight layers (an open sea needs all of them)
| # | Layer | How | Start values |
|---|---|---|---|
| 1 | Swell | Moves the mesh (world position offset), 4 to 5 sine waves in different directions; same formula gives the normal | Lengths 42, 25, 14, 8, 5 m; heights 15, 10, 7, 4, 2 cm for a calm sea, up to 90 cm crests for open sea |
| 2 | Wind waves | One tiling wave texture made from a wave spectrum, sampled at 4 sizes, each turned and drifting its own way | Tiles 92, 31, 12.7 and 4.3 m; slopes 0.20, 0.30, 0.24, 0.17 |
| 3 | Colour by wave height | Dark troughs, mid body, thin bright crests; crests facing the sun glow a little | Three colours of one hue |
| 4 | Colour by depth | Lighter near every shore, rock and pile | Fades over about 7.5 m |
| 5 | Sky reflection | Fresnel: the far sea takes the horizon colour | Exponent 4 to 5; body tint at most 0.5 |
| 6 | Gloss | Smooth near, rougher far, matt on foam | 0.06 near, 0.26 far, 0.7 foam |
| 7 | Whitecaps | Only where the wave texture really folds, drawn as lace | Sparse: a few percent of the surface |
| 8 | Contact foam | Around every rock, pile, hull and buoy: a thin rim, lace, then rings running out | Rim to 35 cm, lace to 3.5 m, rings to 6 m |

**Moving craft also need** bow spray and a wake (`AKitFx` puffs), and a splash for anything that enters the water.

## Distance to the shore (layers 4 and 8)
- **Straight beach:** a `ShoreX` value (BarrowSun).
- **A few rocks:** position and radius of each in the shader.
- **Many rocks, piles or buildings:** a shore-distance texture. Slice every mesh at the water line, draw the shapes into a top-down image, and store the distance to the nearest one. Trenchline does this: `Tools/build_world_kit.py` (`world_prints.json`), then `Tools/world_layout.py` (`T_Shore`).
- **Moving boat or platform:** its outline as a formula in the shader, added with `min()`.

## Recipes
| Water | Layers | Change |
|---|---|---|
| Open sea, day | 1 to 8 | Values above |
| Beach | 1 to 8 | Add surf lines every 6.2 m and wet sand (BarrowSun) |
| Calm lake | 2, 3, 5, 6, 8 | No swell. Ripples at 2.5 and 6 m, weak. Add the sun or moon path |
| Night flood | 2, 5, 6, 8 | Near-black body, large weak ripples, roughness 0.17, screen-space reflections, lights at the water line |
| Shallow flood | 2, 4, 5, 8 | Translucent; red fades first with depth; soft edge over 6 cm |
| River | 2, 3, 6, 8 | All layers drift one way, faster in the middle; foam behind stones |

## Build order
1. Lay out the world first: islands, buildings, buoys, a far shore. Empty water looks fake however good the shader is.
2. Make the textures with `Trenchline/Tools/make_sea_textures.py`. They are our own work (CC0) and tile without a seam.
3. Copy the material from `Trenchline/Tools/build_level.py` (the `# the sea:` block).
4. Build the mesh fine near the camera and coarse far away (`PowderBelow/Tools/blender_sea_grid.py`).
5. Take one full-size frame from the play camera. Fix in this order: contact foam, colour, swell, wind waves, gloss, whitecaps.

## Checks (each can fail)
- [ ] From the play camera you can point at three wave sizes: swell, waves, ripples.
- [ ] Every object touching the water has a foam line, and no square or straight edge shows in it.
- [ ] No repeated pattern from the highest camera.
- [ ] Foam is lace, never a white sheet or grey smear, and whitecaps stay sparse.
- [ ] The far sea meets the sky in a soft haze, with no hard line and no shimmer.
- [ ] Two frames one second apart differ visibly.
- [ ] Swell never lifts water through a deck or leaves a hull hanging in the air.
- [ ] `Failed to compile` is not in the log. In custom shader code, never put `//` in the middle of a line.
- [ ] Wave and foam textures are linear (sRGB off), and the sampler type matches the compression.
- [ ] The sea mesh has no collision and no shadow, and is set as background for occlusion (or it blinks out).
- [ ] No second surface at the same height: anything lying on the water sits 1 to 3 cm above it.
