# Water techniques across the finished games

> Start with `WATER_GUIDE.md` (recipes and checks). This file is the detail behind it.

Surveyed 2026-11-26 from code only (G:\Finished_Unreal_Projects\* and D:\UnrealProjects\DeckOfDrownedStreets). Nothing below was re-checked in a running game. Read `SEA_TECHNIQUE_BarrowSun.md` for the full sea write-up.

## Comparison
| Project | Water type | Method | Looks good for |
|---|---|---|---|
| BarrowSun | Sea with beach surf, tide, foam rings round rocks | Opaque Engine Plane, 3 panned normal textures + HLSL surf/foam/depth colour, tide by WPO. C++ Gerstner procedural grid built but disabled (flicker) | Daylight shorelines, sand under shallows |
| FeatherDaedalusKept | Aegean sea seen from altitude, surf skirt per rock | BarrowSun method at km scale; masked + dithered shore skirt driven by vertex colour | Irregular shores round islands/rocks |
| DeckOfDrownedStreets | Black flood water, turbulent wakes, under-water light pools, rain | Opaque/masked plane, SSR, 3 normal layers, hull cut-out; wake = translucent HLSL noise ring spawned/scaled from C++ | Night water, mirror reflections, impacts |
| SphinxTapsTwice | Expanding shock ring (not water) | Additive unlit disc, Gaussian crest, two discs (crest + halo) | Crisp ring ripples |
| SocksAndSuspects | Splash burst of a wet sock | Sphere drops in an arc + flat spreading disc + flash | Skip splashes, droplets |
| FeatherDaedalusKept | Water-skin burst | 18 sphere drops + 4 shards, gravity 1400 | Bigger sprays |
| GrannyHatchback | Background river | Opaque, drifting noise colour, roughness 0.35 | Cheap background river |
| LongbowAtTheBreach | River + puddles | Pixel-palette tile on a box; puddles = dark tiles 3 cm low; arrow splash = debris | Low-fi rivers/puddles |
| SeedForTheSun | Lava sea | Unlit ISM cube slab, M_Lava | n/a (not water) |

No project has an underwater view, real caustics (only BarrowSun bed webs), or Gerstner waves in use. ChoirOfTeeth has no water.

## 1. BarrowSun sea (surf, depth colour, tide)
Files: `BarrowSun/Tools/ue_import/bs_beach.py:78-166` (M_Sea), `:168-189` (M_WetSand); `Source/BarrowSun/Private/BSProps.cpp:1100-1121` (sea plane), `:1017-1045` (Gerstner swell, disabled at `:1123`), `:1292` (rocks), `:1391` (occlusion). Textures: `SourceArt/Textures/Sea/make_sea_textures.py` (random-phase spectrum, tiles seamlessly).
- Mesh: Engine Plane scale (20000,40000,1) at Z -45, NoCollision, no shadow, lighting channel 1 like the sand, `bTreatAsBackgroundForOcclusion=true`, `bUseAsOccluder=false`.
- Material: opaque, default lit. Normals = 3 `T_SeaWaves_N` layers (380, 1170, 4700 cm; 0/37/-71 deg) on rotated world UVs, weakened with distance and under foam. Fresnel exp 5, base 0.03, mirrors sky via ReflectionVectorWS. Roughness 0.07 to 0.22 by distance, 0.6 under foam. Specular 0.4.
- Shore distance from a `ShoreX` param set per placement in BeginPlay (`ActorX + ShoreLocalX`).
```hlsl
float s = WP.x - ShoreX + h / SLOPE + 70*(W.r-0.5) + 40*(W.g-0.5);      // cm out from moving waterline
float lace = smoothstep(0.52, 0.86, Fo.r) * (0.4 + 0.7*Fo2.r);          // lace, never a white sheet
float w = frac(s/620.0 + T*0.11 + 0.55*(W.b-0.5) + 0.25*(W.r-0.5));    // fronts every 620 cm
float reach = 1.0 - saturate(s/1500.0);
float front = smoothstep(0.84,0.97,w) * (1.0 - smoothstep(0.97,1.0,w));
float surf = (front*(0.12+0.85*lace) + trail*lace*0.28) * reach*reach;
// rock ring (per rock R = x,y,radius): wash + lace + travelling rings
q = length(WP.xy - R1.xy) - R1.z;
rk += (1-smoothstep(0,300,q)) * smoothstep(0.82,1.0, sin(q/13.0 - T*2.0)) * 0.22;
```
Colour: `body = lerp(Shallow, Deep, 1-exp(-d/150))`, sand through shallows `lerp(body, bed, exp(-d/30)*0.88)`, bed caustic webs `ca = smoothstep(0.30,0.62,min(C1.r,C2.r))` from two foam samples (300/390 cm, crossed), sky `lerp(Horizon,Zenith,pow(saturate(R.z),0.45))` by Fresnel*0.7, haze past 1.2 km.
Tide WPO: `h = 5*sin(T*0.55) + 2*sin(T*1.3+1)`, returned as float3(0,0,h).
Gerstner (C++, CPU, procedural mesh 110x90 verts over 130x180 m): waves {len 1500 amp 42 deg 0 steep .6}, {900,18,18,.5}, {480,7,-27,.45}; `C = sqrt(981/K)`, `Q = Steep/(K*Amp*3)`, faded to 0 at shore and grid edges. Disabled: "the moving grid flickered", the player preferred the flat sea.

## 2. FeatherDaedalusKept sea + shore skirt
Files: `FeatherDaedalusKept/Tools/fdk_seascape.py:166-214` (M_Sea), `:281-320` (M_Shore); `Source/.../FDKTower.cpp:200-205` (plane scale 60000 = 400 km), `:1176-1203` (islands with waterline at z=0, surf in slot 1).
- Same as BarrowSun but sizes 5000/14000/45000 cm, distances 2.2-3 km, whitecaps `cap = smoothstep(.45,.7,M.g)*smoothstep(.42,.75,Fo.r)*near` only near camera.
- **M_Shore skirt** (best piece for irregular lake shores): a mesh ring round each rock, vertex colour R = 0 out at sea, 1 at the rock. Masked + temporal dither so it is lit exactly like the opaque sea beneath it.
```hlsl
float p = VC.r;
float w = frac(p*3.0 - T*0.06 + (M.r-0.5)*0.7);                  // wave sets running in
float wv = smoothstep(0.72,0.95,w)*(1-smoothstep(0.95,1.0,w))*smoothstep(0.2,0.75,p);
float edge = smoothstep(0.80,0.97,p);                             // wash against the rock
float foam = saturate(wv*(0.3+lace) + edge*(0.5+0.7*lace) + lace*0.45*smoothstep(0.45,0.95,p));
float op = saturate(smoothstep(0,0.7,p)*0.85 + foam) * smoothstep(0,0.1,p);
// opacity mask dither:
float2 q = PixelPos + float(View.StateFrameIndexMod8)*float2(2.083,4.867);
return A > frac(52.9829189*frac(dot(q, float2(0.06711056,0.00583715)))) ? 1 : 0;
```
Lesson: moderator said "background mountains and water can be higher quality". Texture normals alone read flat from high up.

## 3. DeckOfDrownedStreets black flood water (night, SSR)
Files: `DeckOfDrownedStreets/Tools/DDContent.py:412-477` (M_Water); `Source/.../DDNight.cpp:117-136` (plane + MID), `:1618-1627` (follows boat, hull hole), `:216-232` (post); `Config/DefaultEngine.ini` `r.ReflectionMethod=2`, `r.SSR.Quality=3`.
- Mesh: Engine Plane scale (800,800,1) = 800 m, follows the boat snapped to a 1000 cm grid (`GridSnap`), so world-aligned UVs never slide.
- Material: opaque lit, later Masked for the hull cut-out. Normals = one `T_WaterNormal` at 3 world scales, panned: 1/2600 (0.006,0.002), 1/900 (0.012,0.004), 1/300 (-0.01,0.018) *0.45, summed, then `lerp((0,0,1), sum, Ripple)`. Base colour = noise blotches `Deep (0.004,0.011,0.015)` to `Murk (0.012,0.015,0.013)`. Roughness 0.1, specular 0.7. MID at runtime: `Ripple 0.2`, `Roughness 0.17` ("lights reflect as long broken streaks instead of hundreds of tiny sparkles").
- Post: SSR intensity 100, quality 85, max roughness 0.55; histogram auto exposure 0.22-2.5, bias 1.05; bloom 0.5, threshold 1.2.
- Hull cut-out (opacity mask), driven every frame by BoatPos/BoatFwd:
```hlsl
float2 f = normalize(F.xy + float2(1e-4,0)); float2 d = W.xy - P.xy;
float u = dot(d,f)/HL; float v = abs(d.x*-f.y + d.y*f.x);
float hb = HB * sqrt(saturate(1 - pow(abs(u), 2.4)));
return (abs(u) < 1 && v < hb) ? 0 : 1;
```
- Lights under the water: `M_Glow` additive disc with DepthFade 45 cm (`:310-321`); `M_Streak` rain-rippled reflection pool, a plane 0.8 cm up, scale (4.6,2.6) (`:324-343`, `DDSet.cpp:346-352`); `M_Shadow` dark rounded shape on the surface for sunken cars (`:346-356`).
- Post look: `M_Painterly` Kuwahara + watercolour edge + paper grain (`DDContent.py:563-620`).

## 4. TURBULENCE: DeckOfDrownedStreets M_Wake (churned wake ring)
Files: `DDContent.py:359-409` (material); `DDSet.cpp:1880-1887` (SpawnWake), `:2152-2170` (grow/fade/kill), `:2216-2234` (pushes boat), `:2136-2141` (rescue boat drops one every 0.55 s, 220 cm behind), `:966-973` (falling crate lands: wake + `S_splash_small`); struct `DDSet.h:79` {Mesh, Center, Age, bHitBoat}. Driven by user feedback `_prompts/2026-11-24_feedback2.md:3`: "instead of flat concentric circles, try to make them turbulent ripples".
- No render targets, decals or Niagara. Each wake is one Engine Plane (100 cm) at Z +1 cm, no shadow, with a per-component MID.
- C++ per tick: `Radius = 120 + Age*300` cm; `SetRelativeScale3D(Radius/50)` (UV disc edge = radius); `Strength = clamp(1 - Age/2.6)*0.9`; destroyed at 2.6 s. Gameplay: if `|dist(boat, Center) - Radius| < 45`, push the boat sideways 150*K and roll 28*K once.
- Material: Translucent, Unlit, two-sided. Emissive = Color (0.8,0.9,1)*mask*0.9, Opacity = mask*Strength.
```hlsl
float2 p = (UV-0.5)*2; float D = length(p); float a = atan2(p.y,p.x); float2 q = float2(cos(a),sin(a));
// 3-octave value noise on the unit circle, scrolling in time -> crest radius wobble
n1 += valueNoise(q*f + float2(T*0.3*(i+1), -T*0.23*(i+1))) * amp;   // f 2.5,5,10; amp .5,.25,.125
float wob = (n1 - 0.44)*0.22;
float crestA = saturate(1 - abs(D - (0.80+wob))/0.085); crestA *= crestA;
// ridged noise advected outward = churn inside the ring
float2 cp = p*3.2 - p/max(D,0.05)*T*0.8;  chop += (1-abs(v*2-1))*amp;  cp = cp*2.03 + 7.1;
chop = saturate((chop-0.5)*2.6);
float inside = saturate((0.78+wob-D)*5) * saturate(D*3-0.6);
float foam = saturate((chop+0.35)*1.2);
float body = crestA*foam + chop*inside*0.8;
return saturate(body) * saturate((1.0-D)*6.0);
```
Reuse on the lake (SkimmingForTheSpring): add params `CrestWidth` (0.085), `Chop` (0.8), `CrestRadius` (0.80), `Growth`, `Life`. Multiply Color by a moon-light level (unlit emissive glows on a dark lake). Add DepthFade so it never cuts hard against the shore.
- Stone-skip impact: start radius 15 cm, growth 90-120 cm/s, life 1.4 s, Chop 0.3 (mostly a clean crest), Strength 0.5, plus two thin rings (section 5), plus a splash (section 6). Shrink each later skip (scale by 0.8^n).
- Kelpie's stones (heavy): start 40 cm, growth 220 cm/s, life 2.6 s, full chop; add 2-3 delayed rings (0.25 s apart) and a taller splash column.
- Naiad's dive entry: a "boil" with crest off (CrestWidth 0.01, Chop 1.0), growth 40 cm/s, life 3-4 s; one ring at entry; then bubble pops (tiny rings) above the swim path every 0.3 s.

## 5. SphinxTapsTwice ring ripple (M_FxWave + ASTFxShockwave)
Files: `SphinxTapsTwice/Tools/STFxMaterials.py:15-20, 32-63`; `Source/.../STFxShockwave.cpp:36-77`; use `STCharacter.cpp:366-371`.
Additive, unlit, two-sided disc, DepthFade 6, `TranslucencySortPriority 10`. Params Colour, Strength 6, Fade, Crest 0.85, Width (crest disc 0.045, halo disc 0.12, the halo lagging behind). `Fire(World, Loc, Reach, Duration, Tint)` spawns an actor that grows and dies on its own.
```hlsl
float2 d = UV-0.5; float r = length(d)*2.0;
float crest = exp(-pow((r-Crest)/max(Width,0.005), 2.0));
float inner = (1-smoothstep(Crest-0.02,Crest,r))*smoothstep(0,Crest,r);
float edge = 1-smoothstep(0.94,1.0,r);
return Colour*Strength*(crest + inner*inner*0.22)*edge*saturate(Fade)*saturate(D);
```
Trap: without the material the plane draws as an opaque square. The C++ hides it in that case.

## 6. Splashes
- SocksAndSuspects `Source/.../Combat/SASCombatFX.cpp:378-423`: 9 or 16 spheres burst into the surface half-space (dir = N + rand*0.9 + up 0.35), reach about 48 cm and fall 10 cm at the end (arc). Radius 0.022-0.04, colour (0.55,0.8,1), glow 1.2, shrink over the last 45%. Plus a flat cylinder splat (0.36 scale, z 0.006) that spreads and shrinks, plus a flash.
- FeatherDaedalusKept `FDKWaterSkin.cpp:154-218`: 18 sphere drops scaled 0.04-0.09, velocity 150-420, Z = |Vz|*0.6+120, gravity 1400, shrink after 0.9 s; `MI_WaterDrop` roughness 0.05, specular 0.9, emissive 0.15.
- LongbowAtTheBreach `LBArrow.cpp:98-103`: an arrow crossing Z -10 places debris in the "Water" colour at the exact crossing point, and the shot ends there.

## 7. Simple rivers / puddles
- GrannyHatchback `Tools/GHContent.py:709-734`, `GHLane.cpp:1628-1632`: Plane (560,32,1); Noise (scale 0.004, 3 levels) on WorldPos + Time*Flow(40,12); Deep (0.05,0.17,0.19) to Light (0.16,0.36,0.36); roughness 0.35 "no mirror sheen under SSR"; reeds on the banks.
- LongbowAtTheBreach `Tools/make_textures.py:379-392` (32 px value-noise palette tile with ripple dashes), `LBWorld.cpp:1957` (river box), `:1859-1913` (puddles: dark tiles 3 cm low, never under props).

## Lessons / traps (one-line checks)
- [ ] A huge water plane blinked out under GPU occlusion: set `bTreatAsBackgroundForOcclusion`, turn off use as an occluder, or `r.AllowOcclusionQueries 0` outdoors (BarrowSun).
- [ ] CPU Gerstner procedural grid flickered and was turned off. Prefer normals plus small WPO (BarrowSun `BSProps.cpp:1123`).
- [ ] Never two surfaces at the same depth. Wet sand, wakes and glows sit 0.8-3 cm above the water.
- [ ] Too much fine ripple under SSR gives hundreds of sparkles. Lower Ripple (0.32 to 0.2) and raise roughness (0.1 to 0.17) for long broken streaks.
- [ ] The flicker scan flags rain and water sparkle (DeckOfDrownedStreets `Docs/MORNING_REPORT.md:47`). Keep fine normals weak.
- [ ] "Blue mirror water" missed the black-water idea. Near-black base colour; reflections and glows carry the look (DeckOfDrownedStreets `Docs/IDEA_GAP.md:24`).
- [ ] Water showed as grey cobbles while shaders compiled. Hold the title until compiling is done (DeckOfDrownedStreets `DDHUD.cpp:616`).
- [ ] Water drew inside the boat. Fix with a masked hull cut-out, not sorting.
- [ ] Flat concentric rings were rejected. Wobble the crest with angular noise and churn the inside (M_Wake).
- [ ] Foam fades with distance from the shore (`reach`) and stays lace, or the far water gets white stripes.
- [ ] Set ShoreX and other world parameters in BeginPlay per placement, never as constants.
- [ ] Shore overlays: masked + dithered (lit like the water), not translucent.
- [ ] Additive glows on water need DepthFade (45-50 cm), or they cut hard through hulls and walls.
- [ ] Unlit emissive wakes and rings glow at night: scale them to the scene light.
- [ ] Water plane lighting channels match its surroundings.
- [ ] A large water plane follows the camera or boat snapped to a grid, with world-aligned UVs, so nothing slides.
- [ ] Every tiling water texture tiles without a seam (random-phase spectrum).
- [ ] Texture-normal-only sea reads flat from high up ("water can be higher quality", FeatherDaedalusKept moderator).
- [ ] Sampler type must match texture compression, or the material draws default grey. Search the log for `Failed to compile Material`.
- [ ] SSR only reflects what is on screen. A moon or sky off screen needs an analytic sky term in the material.

## Best recipe: stylised moonlit black-glass lake with cel/ink post (SkimmingForTheSpring)
A calm, enclosed lake: small wind ripples, no swell, a mirror, shoreline lapping, skip ripples and splashes. Pieces marked NEW are not built anywhere yet.
1. **Surface:** start from DeckOfDrownedStreets M_Water (opaque). One plane sized to the lake, or camera-following with GridSnap.
   - Base colour Deep (0.004,0.011,0.015) to about (0.01,0.014,0.02); faint noise blotches.
   - Normals: two wind-ripple layers about 1/250 and 1/600 with slow opposite pans, Ripple 0.08-0.15. No swell layer.
   - Roughness 0.05-0.1, specular 0.7. No WPO tide, or at most 1 cm.
   - Weaken ripples by distance (`lerp(1,0.3,saturate(D/40000))`). Also stops moire at the far shore.
2. **Mirror:** SSR on (`r.ReflectionMethod=2`, `r.SSR.Quality=3`), post SSR intensity 100, quality 85, max roughness 0.55.
   - Sky term `lerp(Horizon,Zenith,pow(saturate(R.z),0.45))` by Fresnel (exp 5, base 0.03), in moon-night colours.
   - NEW: moon glint path `pow(saturate(dot(R, MoonDir)), 400..2000)` into emissive.
3. **Shore lapping:** FeatherDaedalusKept M_Shore skirt (vertex colour R = distance to bank), slow fronts (T*0.03), weak sets (`wv*0.3`), pale grey-blue foam (0.35,0.4,0.45), keep the dither. A dark wet band on the bank stones.
4. **Ring ripples:** Sphinx M_FxWave (crest Width 0.03-0.045 plus a lagging halo at 0.12), pale moon blue, Strength 1-2, DepthFade.
5. **Skip splashes:** per skip, a 9-drop burst (reach 30-48 cm), a flat splat disc, and a small M_Wake. Shrink each later skip.
6. **Turbulence:** M_Wake with the section 4 parameters for kelpie stones (full churn plus delayed rings) and the naiad's dive (boil, crest off, long life).
7. **Underwater view (NEW):**
   - Camera below water Z: post material with dark teal tint, exponential fog by SceneDepth (6-15 m), slight UV wobble (`0.003*sin(9*uv.y+2T)`).
   - Water plane two-sided with an underside look: inverted Fresnel, mirrors the lake bed, bright moon window straight above.
   - Lake-bed caustics from BarrowSun's `smoothstep(.30,.62,min(C1.r,C2.r))`, world-projected, faint, moon-tinted.
8. **Cel/ink post:** keep the water plane and rings out of the normal/depth outline with custom stencil, or ripple normals draw ink scribbles across the lake. Draw only the shoreline as an ink line.
9. **Tune order** (BarrowSun): mirror and colour, then shore lapping, then ripple strength from the play camera, then rings and splashes. Judge each in a full-size frame from the play camera.
