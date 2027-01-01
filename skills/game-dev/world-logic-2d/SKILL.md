---
name: world-logic-2d
description: "Level check for 2D: backgrounds, tilemaps, parallax, isometric and board maps. Load before drawing or judging one."
argument-hint: <game, scene or picture> [low|default|intense]
---

# World logic 2D: one place, not a pile of sprites

The 2D version of `world-logic`. A 2D world fails in two ways: a thing has no reason to be there, or the drawing breaks
its own rules (viewpoint, scale, light, layers). Only what the game's idea or design docs name counts: no invented lore.

`S` below is this skill's `scripts` folder. Needs Python with numpy and opencv-python.

## Modes (pick one; say which in the report)
| Mode | When | What you do |
|---|---|---|
| **low** | one new sprite, one small fix | Sections 3 and 4 on the changed pieces only |
| **default** | a new or changed scene, any layout change | Everything below, one row per kind of thing |
| **intense** | before a release or a recording | Default, plus every screen of every level, each layer alone, the camera at both ends of its travel, and the smallest and widest screen shape |

## 1. World rules, 3 to 8 lines
Who built this place, what is natural, era and materials, climate, and which impossible things exist. A game with several
themes gets one block per theme. A prop, plant or creature belongs only to the themes that allow it.

## 2. Picture rules, written before judging (the part 3D gets for free)
| Rule | Write down |
|---|---|
| **View** | side, top-down, three-quarter top-down, isometric (its angle), or flat board. One per scene |
| **Ground** | side: the line feet stand on. Top-down and isometric: the point of each sprite that touches the ground |
| **Scale** | hero height in pixels, then door, step, table and tree as multiples of it |
| **Light** | the side it comes from, its colour, how shadows look |
| **Pixels and lines** | one pixel size (pixel art) or one outline width (drawn art) |
| **Layers** | list from back to front, with the scroll speed of each |

## 3. Eight questions for each kind of thing
| Question | Fails when |
|---|---|
| Why is it here? | No one in the world uses it; it only fills an empty spot |
| What does it stand on? | Feet, roots or posts above or below the ground line; a platform hanging in air with no chain, post, wall or stated magic |
| How is it reached? | A door above any step, a ladder ending in a wall, a ledge beyond the hero's jump |
| Is it connected? | Pipe, rope, bridge, road or river stops at a tile edge or a screen edge for no reason |
| Does it fit? | Wrong era, climate or theme; clean where it should be worn |
| Same drawing? | Another view angle, scale, light side, pixel size, outline or level of detail than its neighbours |
| Right depth? | The hero walks in front of what is nearer, or behind what is farther; a far thing scrolls faster than a near one |
| Does it behave? | Rain under a roof, light with no lamp, water flowing uphill, a shadow that stays when its owner jumps or leaves |

## 4. Rules by subject
**Standing on the ground**
- Every standing thing has a contact shadow or something at its foot (grass, dirt, stones). A clean cut-out on a clean floor looks pasted on.
- Side view: the ground has a top edge and a body below it. Thin platforms show what holds them.
- Top-down and isometric: sort by the ground point, never by the top or centre. Tall things may hide the hero only briefly: fade them or outline the hero.
- A jumping or flying thing leaves its shadow on the ground, smaller or fainter as it rises.

**Layers and parallax**
- Farther means slower, paler, less detail, less contrast. No exceptions between neighbouring layers.
- Far layers never show a cut bottom, a gap or the empty colour behind them at either end of the camera's travel or on a wide screen.
- Foreground pieces never cover the hero, enemies, pick-ups or the edge of a platform.
- The horizon sits at one height for all layers.

**Can the player read it?** Solid, background, dangerous and usable look different at a glance: the play layer has the strongest contrast. If a background ledge looks solid, it is wrong even when it is pretty. Squint, or shrink the picture to a quarter: platforms and dangers must still stand out.

**Tiles, floors and backgrounds**
- No shape can be found twice on one screen, except the pattern of something built (bricks, planks). At least 4 versions of each common tile, and unique pieces on top.
- Every pair of materials has a border tile (grass to sand, floor to wall), corners included. Never a straight cut between two natural grounds.
- Flesh, moss, lava, roots, snow: one connected shape with a source, a thick edge and gaps, painted across tiles, never one stamped tile.
- A looping layer has no visible seam, and its landmark (a big tree, a tower) does not come round again within about 2 screens.

**Edges of the level** are made of the place: cliff, wall, water, thick forest. Never an invisible wall in open ground.

**Interiors:** a cut-away room shows wall and floor thickness at the cut; windows show this world's outside; every light has a lamp.

## 4b. 2D lighting, depth & physics feel (never say "make it prettier" or "add physics")
Adapted from the 3D `world-logic` spec (section 4d) and `the visual picture guide (PDF, not in this kit)` (Chapter 14) for **what actually works in 2D** (Unity URP 2D, Godot 2D, Spine, pixel or hand-drawn). Name the concrete effect instead of vague adjectives.

**2D rendering, light & atmosphere (what carries over):**
| Fault / goal | 2D technique to specify | Note / caveat |
|---|---|---|
| Flat single-colour walls/floors | **2D procedural noise / tint mask** | Large slow noise breaks tile repeats without redrawing. |
| Flat sprites under moving lamps | **2D normal map** (URP 2D Lights / Light2D) | Great for painted/HD 2D; skip on pure retro pixel art unless intended. |
| Hero blends into background | **1–2 px rim light** (painted or shader edge) | Matches the scene's light side (section 2). |
| Sprites look pasted on | **Contact shadow + corner AO** | Soft dark shape at feet/base and where walls meet floors. |
| Floating jumps / vehicles | **Consistent cast or oval ground shadow** | Shrinks and fades as height rises; never leaves the ground line. |
| Dead, flat water | **Flipped reflection + sine ripple + foam** | Much cheaper than a 3D planar pass; add scrolling caustic shimmer. |
| Layers feel glued together | **Atmospheric perspective + light shafts** | Push far layers paler/lower-contrast; additive diagonal sun beams. |
| Torches / magic look dull | **Selective 2D emissive bloom** (HDR > 1.0) | Keep a visible source; never bloom UI or text. |
| Bright flashes clip pure white | **Subtle LUT / filmic tone curve** | Keeps colour in impacts, fire and explosions. |

*Skip in 2D:* full PBR metallic/roughness maps on flat stylized sprites, triplanar mapping, heavy volumetric raymarched fog, and 3D camera planar passes (a flipped sprite texture is free).

**2D physics & feel (what carries over):**
| Fault / goal | 2D technique to specify | Note / caveat |
|---|---|---|
| Hits/walls pass through | **Simplified 2D colliders** (Box/Circle/Capsule) | Avoid raw pixel-outline polygons on fast bodies. |
| Floaty jumps | **Gravity scaling (1.5–2× fall)** + coyote time | Add jump buffering for crisp platforming. |
| Crates/debris stay frozen | **Rigidbody2D** (sleep offscreen) | Topples, rotates and stacks cleanly. |
| Ice, mud and rubber feel identical | **Surface friction (`PhysicsMaterial2D`)** | Separate grip and bounce per floor type. |
| Balls/debris stop dead | **Restitution (bounciness 0–1)** | 0 for mud, 0.4–0.7 for rubber/wood; too high jitters. |
| Cars/bridges feel stiff | **Spring / wheel joints** (`WheelJoint2D`, `SpringJoint2D`) | Also drives swinging lamps and hanging signs. |
| Capes/flags/grass look frozen | **2D sway / secondary motion** | Bone/verlet or vertex wind shader; keep off solid hitbox. |
| Breakable glass/pots look cheap | **Pre-sliced shard burst** | 2D stand-in for Voronoi fracture: spin, gravity, ground bounce. |
| Impacts feel rigid | **Squash & stretch + hit-stop** | 2D stand-in for soft-body deformation (brief freeze + bounce back). |
| Fast bullets tunnel | **Raycast / circle-cast (CCD)** | Also handles ledge and slope checks cleanly. |

**2D scene build order:**
1. Sky & far horizon → 2. Mid/far parallax silhouettes → 3. Solid play-layer terrain & borders → 4. Wear, decals & contact shadows → 5. Water, reflections & foam → 6. Hero, enemies & interactive props → 7. Additive light shafts & selective bloom → 8. Ambient life (dust motes, birds, fireflies, leaf sway) & non-blocking foreground framing.

## 5. Check it with the scripts (they say where to look, the eye decides)
```
python S/art2d_check.py sprites <folder or png...>     gap under the feet, cut-off sides, mixed pixel sizes
python S/art2d_check.py seam <layer.png> [--axis x|y|both]   does the looping layer join up
python S/tile_check.py <empty-scene picture> --out sheet.jpg    repeats; draws the two matching spots
python S/art2d_check.py selftest
```
- `sprites` reads transparent PNGs, one object each: cut a sprite sheet into frames first. A gap is fine when the pivot sits at the feet instead of the image bottom, or in a jump frame.
  Wall, fence and road pieces are meant to run into their neighbours: "cut off" is fine for them. A sprite trimmed tight on both sides is not judged for cuts.
- `seam` needs one whole layer or one single tile. On a sheet of several tiles its answer means nothing: cut one tile out first.
- `tile_check.py` on built patterns (bricks, planks) may say REPEATS: fine when only the pattern matches, not a stain or a crack. The hint about a camera in its help is for 3D.
- A score proves nothing by itself. View, scale, light and depth have no script.

## 6. Look at the real thing
Judge full-size pictures from the running game, not the editor: hero standing at each kind of thing, hero jumping, camera at
both ends. With only a picture (concept art, a mockup), use sections 2 to 4 and mark each fault on it with a number.

## 7. Report
For a game, write `Docs/world_logic_2d.md`: the mode, world rules, picture rules, then one row per kind of thing:
```markdown
| Thing | Why it is here | Stands on | Reached by | Same view, scale, light | Layer | Picture | Verdict |
|---|---|---|---|---|---|---|---|
```
No empty cells. Fix a FAIL **in the scene** (move, support, redraw, re-layer, remove) and fix the rule that made it, not one
spot. Then take a new picture. In chat: verdict first, the worst faults with where they are, and what was not checked.
In `D:/UnrealProjects` the v1 gate still reads `Docs/v1/world_logic.md` (item WD-11): fill that table too.

## Common mistakes
- Judging sprites one by one. Most 2D faults only show side by side, in the scene.
- Explaining a fault away with a story the game never tells.
- Mixing art packs without redrawing: scale, outline and light give it away at once.
- Fixing a floating prop by moving that one, when the pivot of the whole set is wrong.

## Full description (for search)
Load when the person types /world-logic-2d, or before drawing, laying out or judging a 2D level, background, tilemap, parallax scene, isometric or top-down map, board or level-select map in any engine. Checks that everything in the picture makes sense inside the game's world and holds together as one drawing - why it is there, what it stands on, how it is reached, one viewpoint, one scale, one light, right layer order, readable platforms, no visible repeats or seams, no floating or cut-off sprites. Three modes, low / default / intense. For 3D levels use world-logic.
