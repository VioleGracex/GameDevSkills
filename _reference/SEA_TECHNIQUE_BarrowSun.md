# Sea technique (from Thief of the Barrow Sun)

> Start with `WATER_GUIDE.md` (recipes and checks). This file is the detail behind it.

Use this for any future sea, lake or shoreline. Everything below is in the BarrowSun project as merged on 18 Nov 2026. Original work: the textures are script-made, no downloads. Values were read from the code; I did not re-check them in the running game while writing this.

## Files
| What | Where |
|---|---|
| Wave, foam and noise textures (script) | `BarrowSun/SourceArt/Textures/Sea/make_sea_textures.py` |
| The three textures | `SourceArt/Textures/Sea/T_SeaWaves_N.png`, `T_SeaFoam.png`, `T_SeaNoise.png` |
| Sea material graph and wet-sand material (built in the editor by Python) | `BarrowSun/Tools/ue_import/bs_beach.py` |
| Beach, slope, sea plane and wet sand placement (C++) | `BarrowSun/Source/BarrowSun/Private/BSProps.cpp`, the `BeginPlay` beach block (around lines 1000-1110) |
| Sand material | `MI_BeachSand`, Poly Haven coast_sand_01 (CC0), via `bs_beach.py` |

Note: the header comments in both scripts still show old run paths (`SourceArt/Generated/...`, `_tools/ue_qa.py`). Use the paths above.

## Geometry (all cm, Unreal units)
- **Beach:** flat sand 15 m out from the door, then a ramp from X = 1490 sloping **4 degrees** down (`Slope(-4,0,0)`).
- **Sea level:** `SeaZ = -45`, 45 cm under the sand.
- **Shoreline:** where the slope meets sea level: `ShoreLocalX = 1490 + 45 / tan(4 deg)`. The material gets it as the `ShoreX` parameter, in world X (`ActorX + ShoreLocalX`).
- **Sea plane:** Engine `Plane` at scale (20000, 40000, 1), so about 20 km out to the horizon. It sits at X = 1,001,700 and never under the barrow (its pits would show).
- **Wet sand:** a dark see-through plane 1 cm above the slope, from the waterline up 280 cm.

## Material: `MI_Sea` (from `M_Sea`)
The sea is one opaque material on a plane. No translucency, no real waves. Its parts:

1. **Three wave normal layers** from `T_SeaWaves_N` at three scales and angles (380, 1170, 4700 cm), plus a very large noise tile (23000 cm). Each uses a rotated, scrolled world UV (`wave_uv`).
2. **Shoreline surf, foam and lace** (`sf`, returns distance-from-shore and foam amount). Fronts travel toward the beach every 620 cm and fade out 1500 cm from the shore. Foam is the `T_SeaFoam` lace, never a solid white sheet.
3. **Rocks** (three positions `R1..R3` with radius) get their own foam ring with ripples.
4. **Normals** combine the three layers, weakened far out and where foam sits (`k`). Normal strength `WaveStrength = 1.0`.
5. **Colour** (`col`): shallow turquoise `(0.05, 0.33, 0.34)` to deep blue `(0.012, 0.10, 0.21)` by distance from shore, with sand showing through the shallows (`exp(-d/30)`), light caustic webs on the bed, Fresnel reflection of the sky (`exponent 5`, base reflect 0.03), a horizon haze past 120 m, and white foam on top.
6. **Roughness** 0.07 near, up to 0.22 far, 0.6 under foam. **Specular** 0.4.
7. **Tide:** the whole sheet moves in height by `5 sin(0.55 t) + 2 sin(1.3 t + 1)` cm through World Position Offset, so the waterline moves up and down the sand.

## Wet sand (`M_WetSand`)
A see-through dark sheet on the slope, from the waterline (`ShoreX`) up to where the highest wash reaches, with the same wave-normal wobble so its edge moves.

## Lessons (each one is a check that can fail)
- A flat sea needs its **normal** to move and its **colour** to change with depth. A plane with one colour reads as a painted floor.
- Set `ShoreX` **per placement** in world X. If the actor moves, the shoreline and the foam move with it, so set it in BeginPlay, never a constant.
- Foam at the waterline must fade by distance from shore (`reach`), or the far sea gets white stripes.
- Keep the sea plane at `NoCollision` and `CastShadow false`, and set its lighting channels to match the dawn sun (channel 1 only) so it is lit like the sand.
- Water sitting 1 cm over the sand (wet sand, roughness) avoids flicker. Never put two surfaces at the same depth.
- Textures must tile without a seam: `make_sea_textures.py` builds them from a random-phase spectrum, so they tile by design. Any new sea texture needs the same check.
- The tide is World Position Offset, so the sheet moves but the collision of the sand stays put. Keep tide amplitude under 10 cm.

## Tuning order for a new sea (biggest visible gain first)
1. Shoreline: slope, `ShoreX`, the surf front spacing and reach.
2. Colour by depth: shallow and deep colours, sand showing through.
3. Sky reflection: Fresnel exponent and roughness with distance.
4. Normal strength and layers, so crests read at the play camera's distance.
5. Foam: lace, rock rings, edge foam.

Check each one from the real play camera in a full-size frame, not from a close-up.

## Open items
- The sea was merged to main and built, but no reviewer has yet checked it in the running game for looks. Judge it from a frame before reusing it as "good".
- The `bs_beach.py` header says the textures were made "for FeatherDaedalusKept". That is the only mention of another game, and it is unclear whether FeatherDaedalusKept uses the same files. Check before reusing them there.
- `make_sea_textures.py` and `bs_beach.py` both still show old run paths in their headers.
