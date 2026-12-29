# Lava: build it right the first time

Start here for any lava, magma or molten metal. Read it, copy the layers, run the checklist at the end.
Written 15 Dec 2026 from the FalseRelief moderator note ("can be improved by a lot"), the frames `FalseRelief/_work/r6/lavaA.png`, `lavaB.png` and the code of `lavaflow` in `_tools/levelkit/ue_kit.py`. General method; the numbers are starting values to tune on a real frame.

## Why lava reads flat
Real lava is **not one bright liquid**. It is a dark, slow, cracked skin riding on a bright liquid: you see the skin (dark, rough, matt) and the glow showing through gaps. Flat lava = one colour, no dark, no gaps, nothing moving at a speed the eye notices. Three tests it must pass: (1) at least 4 clearly different brightness steps in one still, (2) dark crust and bright seams both visible at once, (3) in 2 seconds of video you can point at a plate and see it travel.

## The seven layers
| # | Layer | What the viewer sees | Build |
|---|---|---|---|
| 1 | Molten body | Deep red-orange liquid, brighter and yellower where hot | Emissive gradient from a slowly moving height field (layer 2), 3 colours: deep red, orange, pale yellow (hot spots only) |
| 2 | Crust plates | Dark, matt grey-brown slabs with soft edges, 30 to 70% of the surface in slow lava, 5 to 15% in fast channels | Mask from a warped tiling height texture, threshold with a soft step. Plates move SLOWER than the liquid under them |
| 3 | Glowing seams | Thin bright cracks between plates, widest where plates pull apart | Seam = ridge of the same height field: `1 - abs(h*2-1)` then narrow power. Brightest, yellowest part of the picture |
| 4 | Surface motion | Plates drift, split, merge; bright streaks stretch along the flow | Flowmap (two-phase) or two advected layers at different speeds, see below |
| 5 | Bank glow | Rock beside the lava glows orange for 1 to 3 m; crust thickens and goes dark at the edge | Vertex colour distance-to-bank on the lava mesh; emissive on the rock mesh edge or point lights; a lava-lit tint, not a flat decal |
| 6 | Heat and smoke | Shimmering air above, thin smoke, embers rising and dying | Niagara: embers + smoke sprites; optional refraction shimmer plane. Cheap, subtle |
| 7 | Light | Lava lights its surroundings and the hero's side facing it | Warm point lights low over the lava, radius 5 to 20 m, slight slow flicker (under 2 Hz) |

## Material graph recipes (Python/Custom HLSL, no hash noise)
Use only **tiling textures** (CC0 rock/lava height or a smooth noise texture made by script: low-pass filtered, tileable) plus sine warps. Never `frac(sin(dot(..)))`, Voronoi cell hash or per-pixel random: they sparkle in motion.

**1. Flow direction.** Straight `P.x - T*speed` slides the whole pattern like a conveyor belt and ignores river bends. Instead bake the flow into the lava mesh vertex colour (G,B = flow direction * 0.5+0.5, R = bank distance, A = speed). Then use the two-phase flowmap trick:
```
float2 fl = (VC.gb*2-1) * VC.a;            // flow vector, cm/s scale in UV units
float  ph0 = frac(T*0.12), ph1 = frac(T*0.12+0.5);
float2 uv0 = uvBase - fl*ph0, uv1 = uvBase - fl*ph1;
float  k   = abs(ph0*2-1);                  // blend weight, triangle wave
h = lerp(tex(uv0).r, tex(uv1).r, k);        // no visible reset, pattern keeps travelling
```
Add a different tile size/offset per layer (see 3) so the two phases do not read as a repeat.

**2. Domain warp** (makes it liquid, not scrolling): sample a big soft texture at tile ~25 m, use `(sample-0.5)*0.4` as an offset to the UVs of the finer layers. Warp strength changes with time slowly: `+ 0.15*sin(T*0.2+P.y*0.002)`.

**3. Three height layers.**
 - `hA` large plates: tile 12 to 20 m, drifts at 0.4x flow speed (crust)
 - `hB` mid detail: tile 4 to 6 m, 1.0x flow speed, warped by hA
 - `hC` fine grain: tile 1 to 1.5 m, 1.6x flow speed, adds roughness texture to the crust only
 Different speeds make parallax: the plates visibly slide over the glow.

**4. Crust mask and seams.**
```
float h  = 0.6*hA + 0.4*hB;                       // 0..1
float plate = smoothstep(Th-0.06, Th+0.06, h);     // Th: 0.55 = mostly lava, 0.40 = mostly crust
float seam  = pow(saturate(1 - abs(h-Th)*7), 2.2); // thin bright line at the plate edge
plate = saturate(plate + (1-VC.r)*0.8);            // crust closes in toward the banks
```
Plates must have *edges*: a crust that is a smooth gradient is the "flat orange" look. Keep the transition 6 to 12% of the height range wide.

**5. Colour and emissive (fixed exposure EV100 about 10).** Emissive is in scene luminance; under fixed exposure 1.0 is NOT "white". Calibrate once: render a ramp of emissive 0.5, 1, 2, 4, 8, 16, put the result through the real tonemapper and note the value where red channel clips (about 220/255). Then:
 - crust: emissive 0.02 to 0.08 x hot colour (dull red under-glow), base colour dark brown-grey, never black
 - molten body: 0.25x to 0.6x of the clip value, deep red to orange
 - seams and hot spots: up to 1.0x the clip value, pale yellow only here
 - a pulse of 8 to 12% over 3 to 6 s, phase from world position
 Rule: no more than 10% of the lava pixels may be at the clip value. If the whole lava is one flat saturated orange, emissive is 3 to 10x too high (the frames show this).
 Colours: deep (0.35,0.04,0.0), orange (1,0.28,0.03), hot (1,0.75,0.25) scaled by the numbers above. Keep it inside the game's palette; lava is usually the one place allowed to be the warmest, most saturated colour.

**6. Roughness and normal.** Crust 0.85 to 0.95 with the rock normal map at 0.8 strength (only where plate = 1). Molten 0.15 to 0.3 so the sky/sun shows as a soft highlight; blend by the plate mask. Normal from `hB` slope for the molten part, tiny strength 0.2, so surface has relief when the sun hits.

**7. World position offset.** Keep it only if the mesh has vertices every 1 m or less; a 5 cm swell is invisible and costs nothing visually. Prefer a few large slow bulges (20 to 40 cm, 8 to 20 m wide) inside crust plates, and push plate vertices up a little so edges catch light.

## Speed that can be seen
Judge from the play camera, not the editor. A texture feature must cross about one feature width in 3 to 6 s. With a camera 30 to 60 m away and 5 m features that means 100 to 250 cm/s for the molten layer, 40 to 100 cm/s for crust plates. Speeds under 50 cm/s are invisible at that range (a pixel per second). Pulses and brightness changes in the seams help: a seam brightness wave travelling down the flow (`sin((dot(P,flowDir)-T*200)*0.004)`) is read as moving heat even when plates are slow.

## Niagara (embers, smoke, shimmer)
Cheap, GPU, spawned from a lava surface source (rectangle or spline along the river), pooled by Niagara, no spawn near the hero closer than the rules say.
 - **Embers:** 15 to 40 per 10 m of river, sprite 1 to 3 cm, lifetime 2 to 4 s, rise 40 to 120 cm/s, curl-noise drift, colour hot yellow to deep red to nothing, additive/unlit, emissive about 0.5 to 2x clip value only at birth, size and brightness fade to 0. Sparse beats dense.
 - **Smoke:** 6 to 12 large soft sprites per 10 m, 1 to 3 m, lifetime 6 to 10 s, grey-brown, lit from below by lava (warm underside), opacity 0.05 to 0.15, translucent. Keep it low so it never hides the hero or the path.
 - **Heat shimmer:** optional; a translucent refraction plane above the lava with a slow normal-map distortion of 1 to 2 px. If it shows as a visible rectangle or shifts at screen edges, drop it.
 - **Pops:** rare bubbles (a bright blob that swells and bursts with a few embers) every 3 to 8 s per 10 m; sound goes with it.
No fixed pattern in screen space, no full-screen effect.

## Lighting
 - 1 point light per 6 to 10 m of river, 40 to 80 cm above the lava, warm (1.0,0.38,0.08), intensity chosen so rock within 3 m reads orange and 10 m away still lit; radius 10 to 20 m; no shadows (or one shadowed per section if it fits the 6-light budget).
 - Do not rely on lights alone: add emissive on the rock mesh edge (bank glow, layer 5) so the glow reaches walls that no light touches.
 - Lava lights from BELOW: undersides of ledges, pillars, bridges, the hero's legs. Check one frame of a ledge underside.
 - Slow flicker 3 to 8% intensity, 0.3 to 1.2 Hz, different phase per light, driven from C++ time (not noise).

## Free texture sources (CC0 only, record each at download)
 - ambientCG (ambientcg.com): search "lava" (CC0). Check the licence line on the asset page before use; I could not confirm exact asset IDs from search.
 - Poly Haven (polyhaven.com): no dedicated lava set known; use its volcanic/dark rock and cracked ground for crust, and use rock height maps as the flow height field.
 - ShareTextures "6 free lava magma textures": all six listed as CC0 ([sharetextures.com/blog/6-free-lava-magma-textures](https://www.sharetextures.com/blog/6-free-lava-magma-textures)).
 - OpenGameArt: "lava texture" (CC0, tileable 512x512) and "Volcanic lava" (CC0, 8k): [opengameart.org/content/lava-texture](https://opengameart.org/content/lava-texture).
 - Banned: Poliigon, Fab/Marketplace, anything without a licence you can show. Save the raw download in `asset-library/Textures/`, convert to a single-channel tiling height map for the flow layers.
 Usage: lava photos make good *height/seam* masks (take the luminance, blur 2 px, tile check), not a final colour. Colour always comes from the 3-colour ramp so it stays on the palette.

## Art-style hazards (post-process look)
 - A duotone or ink post-process flattens lava into 2 to 3 flat colours. Keep lava OUT of the posterise range: let red-dominant pixels bypass the duotone (FalseRelief's `h` mask does, but only when `r - max(b, 0.92g) > 0.1`; pale yellow hot spots fail that test and get posterised) or add lava to a stencil/custom-depth bypass.
 - If the style already paints orange on sun-lit stone, the lava loses its separation. Lava must be clearly brighter and more saturated than any lit stone, or the stone overprint must be pulled back near lava.
 - Post grain must not be a fixed screen hash; prefer a tiled film-grain texture offset by frame count.

## Checklist (judge from a still AND from 2 s of moving clip)
Still, full size 1080p, play camera:
 [ ] 4 or more brightness steps in the lava (dark crust, deep red, orange, hot seam)
 [ ] crust plates have edges; seams are thin and brighter than the body
 [ ] no more than 10% of lava pixels at the clip value; no flat one-colour area larger than a hero
 [ ] banks: crust thickens and darkens, rock beside it glows warm
 [ ] undersides and walls near lava are lit warm; hero side facing lava has a warm rim
 [ ] colours stay on the palette; lava is the warmest, most saturated thing in frame
 [ ] smoke/embers present but not covering the path
Clip (8 consecutive frames of a still camera, then of a camera pan):
 [ ] plates visibly travel and at least two layers move at different speeds
 [ ] flow follows the river bends (not one world direction)
 [ ] no sparkle, no shimmering pixels, no repeat reset or pop every few seconds
 [ ] seams brighten and fade slowly; no flicker above 2 Hz
 [ ] pan test `_tools/shimmer/pan_flicker.py` under 2%

## Current FalseRelief lava vs this guide
`lavaflow` (`ue_kit.py:145`, called `build_level.py:16`, mesh slot `Inlay` of `Gorge`). What is right: no hash noise, two layers with domain warp, glossy-molten vs matt-crust roughness, bank crust from vertex R, point lights along the river (`build_level.py:146`, 5200 intensity, 2600 radius, unshadowed).

What makes it flat (cause in the code, seen in `lavaA.png`/`lavaB.png`):
1. **One huge, smooth pattern.** The warp field `q` is `/760` and `r` `/420` cm with 1 to 3 sine terms, so features are 10 to 20 m wide on a river 6 to 10 m wide: the visible area is almost one value. The rock texture `ta` is used only for a faint bias, so there is no fine detail at all.
2. **No crust in mid-channel.** `crust=smoothstep(.30,.48,c)` where `c=f1+bank*.9`; with `f1` centred near 0 only the banks cross the threshold. Mid-river is all molten, so no dark/bright contrast (frames show a single orange mass with a dark rim).
3. **Emissive too hot and too flat.** `molten=lerp(H*.30, C*1.9, core^2)+C*2.4*rim`, with `C=(1,.62,.16)`: green channel up to 1.5 to 4.6 clips under tonemapping and the result is one saturated orange (frames: posterised orange, no gradient). Seams (`rim`) are thick (`abs(c-.2)*5`) so they are not thin lines.
4. **Motion not readable.** `P.x - T*26..110` cm/s, i.e. a pure +X slide; speeds 26 to 110 cm/s at 30 to 60 m are about a pixel a second, and the same direction everywhere even where the river bends. WPO 5 cm / 3 cm is invisible.
5. **Post-process fights it.** `inkpp` duotone maps luminance to slate, ice, paper and only keeps red-dominant pixels; the stone gets the same signal orange from the overprint, so lava and sun-lit stone are the same orange (compare right-hand terraces in `lavaA.png`). Orange freckles on the walls are also read as lava-lit rock when it is overprint.
6. **No embers, smoke, bank-glow material or pops**, only the point lights.

### Concrete changes (in order of visible gain)
1. Rebuild the mask: three height layers (tiles ~16 m, 5 m, 1.2 m) from a tiling height texture, crust threshold giving 35 to 55% dark plates mid-channel, soft step width 0.12, seams as `pow(1-abs(h-Th)*7, 2)`.
2. Re-calibrate emissive: crust 0.05, body deep red to orange up to 0.5x clip, seams yellow up to 1.0x; run a ramp render once; cap pixels at clip to 10%.
3. Flow along the river: bake flow direction and bank distance into the `Gorge` lava vertex colour (G,B direction, R bank, A speed) in the Blender/mesh export, use two-phase flowmap, speeds 100 to 250 cm/s (liquid) and 40 to 100 cm/s (crust plates), plus a travelling seam-brightness wave.
4. Make lava survive the riso pass: widen the red-dominance bypass (or write lava to custom stencil and skip duotone on it) and reduce the orange overprint on stone within ~10 m of lava so lava is the warmest, most saturated thing.
5. Add Niagara embers + low smoke along the rivers (C++ spawns, a few systems only), emissive bank glow on rock edges and a slow per-light flicker on `LavaGlow_*`.
