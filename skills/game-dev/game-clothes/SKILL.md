---
name: game-clothes
description: "Clothes, boots, armour, uniforms, hats, wigs for rigged characters: what is one mesh, a separate part, a normal map or nodes. Load before making or fixing any."
---

# Game clothes that bend right and look made

**Why clothes kept coming out badly:**
- Primitives (cylinder sleeves, box torsos) were glued round a body.
- Weights were painted by guess, or copied from the nearest bone.
- Flat colour was used with no cloth texture.
- The character was never checked in a pose.

**What worked on ExampleGame** (1745 soldiers and ExampleGame, accepted 3 Dec 2026), in order:
1. **Good starting assets.** An artist-made, rigged, CC0 base body with a full skeleton, plus a legal clip library. Never a mannequin and never code-made anatomy.
2. **Clothes from the body.** Each garment is a copy of the body's own surface, cut, smoothed like cloth and pushed out. It inherits the skin weights, so it bends exactly like the body.
3. **Model what still shows anatomy.** Coat torso and welded sleeves, skirts, cuffs, epaulettes are each modelled to numbers measured from a turnaround. Weights come from the body or the cloth under the piece, then are smoothed.
4. **Fix in poses, not in rest.** Clamp the clip's joint roll, smooth the weights at the shoulder, and add DQS-derived corrective morphs. Check clearance and poke-through on real clip frames.
5. **Materials make it expensive.** Tileable procedural wool, linen, felt and braid maps (normal plus mask), UVs at 1 unit = 10 cm, and crease occlusion in vertex colour.

Load `human-anatomy` and `depth-fighting` too. Joint limits are in `_reference/JOINT_LIMITS.md`. All Blender runs go through `python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- <blender ...>`. 3D work runs on Opus 5.5 high, 3 rounds per asset, then rebuild.

## First: one mesh, own piece, separate asset or picture (person's rule, 29 Dec)
Illustrated guide with right and wrong renders: `the clothes picture guide (PDF, not in this kit)` in this skill folder (26 pages). Sort every part of the turnaround into these four groups **before** modelling, and write the list on the card.

| Group | Test | Parts |
|---|---|---|
| **One surface** | The material runs on and it bends | Boot upper (shaft to toe), shirt with sleeves, both trouser legs, glove with fingers, hood with its garment |
| **Own piece, same mesh** | Other material or thickness, lying on the cloth. Modelled apart, weights copied from the cloth under it, joined before export | Sole and heel, laces, eyelets, belt, buckle, buttons, collar, cuffs, pocket flaps, straps |
| **Separate asset** | The game swaps, drops or simulates it | Cape, robe, long skirt, helmet, hat, armour plate, holster, swappable gear |
| **Picture only** (normal map) | Not visible in the black outline at play distance | Weave, seams, small wrinkles, stitches, sole pattern, scratches |

- **Never a plain cylinder, box or ball as clothing.** A boot is lofted in rings: inside the lip, over the edge, shaft, narrow ankle, rings fanned round the instep, foot, closed toe. 16 to 24 points per ring. The sole is a copy of the footprint pushed out 5 mm, with the upper sunk 3 to 5 mm into it.
- **At least three rings at every joint** (elbow, knee, shoulder, hip, ankle, finger).
- **Every visible edge has thickness:** shirt 2 to 3 mm, coat 5 to 6 mm, leather 4 to 10 mm. Folded hems for close-ups. Delete inner layers deeper than about 5 cm.
- **Weld a glTF body before copying clothes from it** (`remove_doubles`, 0.02 mm). glTF splits the mesh along UV seams, and smoothing or pushing out then opens those seams.
- **Geometry Nodes: yes** for many small copies along a line or surface (stitches, studs, rivets, chain, braid, fringe). **No** for the garment itself, single buckles, or anything needing hand-made weights.
- **After nodes:** Realize Instances, apply, then check that every copy has skin weights (measured in Blender 5.3.1: copies placed on the garment's own points inherit them; copies placed on a separate curve or point object have none and stay behind when the character moves). Missing: Data Transfer from the garment. Then one weight per stud or button, and check UVs and material slots.
- **Shader nodes do not export:** bake them or rebuild them in Unreal.
- **Cloth simulation** is for finding folds on skirts, capes and loose shirts. Freeze the frame and rebuild it clean. Never for boots, belts, gloves or armour.
- **Budgets in four-sided faces (Reallusion guideline):** shirt 3,000 to 10,000, jacket 5,000 to 12,000, long coat 5,000 to 10,000, trousers 3,000 to 7,000, gloves pair 1,000 to 3,000, boots pair 2,000 to 4,000.

**Part by part** (which group each piece of a garment belongs to):

| Clothing | Main group | One connected surface | Own pieces laid on top | Picture only |
|---|---|---|---|---|
| Boots, shoes | One surface | Upper from shaft to toe | Sole and heel, laces, eyelets, strap, buckle | Creases, small stitches |
| Trousers | One surface | Both legs and the seat, waist to hem | Belt loops, pocket flaps, fly button | Side seams, knee wrinkles |
| Shirt, tunic | One surface | Body and both sleeves, welded at the shoulder | Collar, cuffs, buttons, button strip | Seams, weave |
| Jacket, coat | One surface | Collar line to hem, sleeves welded in | Lapels, cuffs, pockets, buttons, lining | Seams, small folds |
| Gloves | One surface | Palm, back and all five fingers | Wrist strap, knuckle plate | Finger seams |
| Short skirt, kilt | One surface | One ring at the waist, then a panel over each thigh | Belt, trim band | Fine pleats |
| Long skirt, robe, cape | Separate asset | One clean sheet | Clasp, hem weights | Weave, stains |
| Belt, strap | Own piece, same mesh | One band with thickness, shaped on the cloth | Buckle, loop, holes at the end | Edge stitches |
| Armour plate | Separate asset | One plate per bone | Rivets, straps | Scratches, engraving |
| Hood | One surface | With the garment it is sewn to | Drawstring | Seams |
| Hat, helmet | Separate asset | Crown and brim | Band, badge, chin strap | Felt, dents |
| Chainmail | Picture only | A plain shirt under the pattern | Edge row of real rings, only for close-ups | All the other rings |
| Zip | Own piece, same mesh | | Slider and pull tab | Teeth, unless it is a close-up |

**Delivering the outfit to Unreal:**

| The game | Export | Good | Cost |
|---|---|---|---|
| One fixed outfit | Everything joined in one skeletal mesh, one material slot per cloth type | Cheapest to draw, nothing slips | No swapping |
| Armour changes in play | One skeletal mesh per slot (head, top, legs, hands, feet), all on the same skeleton | Any mix of pieces | Each piece is drawn on its own |
| Many outfits, many characters on screen | Separate pieces, merged when the outfit is chosen | Flexible and cheap to draw | Most setup, and no morph targets |
| Helmet, holster, hat | A stiff mesh on one bone or socket | Easy to drop or throw | Cannot bend |

With swappable pieces, choose fixed cut lines at the waist, wrist and shin, and make every garment obey them.

## Scripts (`.claude/skills/game-clothes/scripts/`)
| File | What it does |
|---|---|
| `clothes_lib.py` | Blender library. The `Ctx(body, armature)` methods: <ul><li>`layer()` makes a garment from the body (cut, smooth, push out, thicken, keep the body's weights).</li><li>`sleeve_ease`, `elbow_folds`.</li><li>`trim_covered` deletes under-layer faces the outer layer hides.</li><li>`rigid` binds a prop to one bone; `modelled` skins a modelled piece from body or cloth weights and smooths them.</li><li>`hide_body` deletes covered skin and keeps a cloth-coloured under-layer.</li><li>`uv_by_area`, `crease_ao`.</li><li>`corrective` makes DQS→LBS shoulder morphs.</li></ul>Plus the free functions `WeightSource`, `smooth_weights`, `weights_knn`, `rigid_islands`, `skirt_weights`, `clearance`, `poke_through`. |
| `build_outfit.py` | A worked example. It builds trousers, shirt, lined jacket with eased sleeves and elbow folds, cuffs, collar, boots on a shoe last, belt and hat. It then trims, hides skin, sets UVs and AO, checks the clips, exports the FBX and renders 4 views. Every height comes from the bones. Copy it to `<Game>/Tools/` and change the OUTFIT block.<br>Tested on Quaternius UBC on 4 Dec 2026; its 4-view render is `example_outfit.jpg`. It is a starting scaffold, not a finished costume. In that render:<ul><li>The jacket still shows chest shape: build the torso as a modelled piece (step 5).</li><li>The belt stands off at the sides.</li><li>Trouser specks show at the boot tops: raise the boot top or trim the trousers under the boots.</li></ul> |
| `cloth_maps.py` | Tileable cloth maps, made by us, CC0. Plain Python with numpy and PIL. Kinds: Wool (twill broadcloth), Braid (metal galloon), Hair, Linen, Lace, WigLock, Felt.<br>Run `python cloth_maps.py --out <Game>/asset-library/Textures/Original/<Hero> --prefix <Hero> [Kind ...]`.<br>It writes two maps per kind:<ul><li>`_N`: OpenGL normal. Flip green in UE.</li><li>`_M`: R occlusion, G roughness offset around 0.5, B colour variation around 0.5.</li></ul> |

The original, longer ExampleGame scripts are at `F:\UnrealArchive\ExampleGame\Tools\` (not on this machine, checked 6 Dec 2026: work from `scripts/` here):
- `sc_human.py`: the whole cast, garment layers, straps, epaulettes, jabot.
- `sc_coat.py`: the modelled 1745 coat from turnaround tables.
- `sc_puff_v3.py`: textured cloth, wig, jabot.
- `sc_puff_v5.py`: the shoulder fix, folds, correctives.
- `sc_puff_mats.py`: the material table.
- `sc_chars_lib.py`: load, normalise, key, export and render helpers.

Read those when a garment type is not in the example.

**Blender 4.4+ / 5.x trap:** assigning `animation_data.action` alone plays nothing, because the action slot must be set too (`clothes_lib.set_action`). Without the slot, every posed check silently measures the rest pose. Clearing the action leaves the last pose on the bones, so reset `matrix_basis` before rendering or exporting.

## Order of work (one character fully done before the next)
1. **Base body and clips.** Use an artist-made rigged body with a face, eyes and a full skeleton.
   - **Body:** Quaternius Universal Base Characters (CC0, UE-named 65 bones, T pose), Microsoft Rocketbox (MIT), or a CC0/CC-BY body with its licence recorded.
   - **Clips:** Quaternius Universal Animation Library on the same skeleton. Search `_tools/clip_catalog` first. Mixamo is fine too, except for games in `_reference/contract/games.txt`.
   - **Reshape the body in rest pose before any garment:**
     - Slim superhero arms (×0.78 about the arm axis) and the chest.
     - Scale the head ×1.06 to ×1.08 by Head weight.
     - Add belly and jowls for a plump hero.

   Every garment is copied from this reshaped body.
2. **Turnaround.** Make one front, side and back reference of the outfit in the game's style (`mf-bei`, slot 3). Measure it on a grid: pixel row → z.
3. **Layers from the body, under-layers first:**
   - **Order:** breeches/trousers → shirt/waistcoat → stock/collar → boots or gaiters → coat → lapels and cuffs → lace and braid.
   - **Offsets:** each layer passes `over=` the layers under it.

     | Layer | Offset from the body |
     |---|---|
     | Tight | 7 mm |
     | Waistcoat | 10 mm |
     | Coat | 20 mm, with 6 mm solidify and a 6 mm gap over the layers under it |
     | Lapels | 23 mm |
     | Cuffs | 30 mm, 10 mm thick |
     | Lace on facings | +3 mm |
   - **Smooth passes:** 2–4 for tight pieces, 10–12 for a waistcoat, 16–18 for a coat or boots. This hides muscle and toes.
   - **Clean edges:**
     - Cut with smooth implicit functions (`bm_cut`).
     - Relax hems with `edge_smooth=6..8`, or they read as torn.
     - Give every piece real thickness (solidify, rim on), so no edge looks like paper.
4. **Shape fixes on layers:**
   - `sleeve_ease`: sleeves are loose tubes, so no biceps show.
   - `shoe_last`: toes never show through leather.
   - Pull the groin flat under breeches.
   - Cut the waistcoat front up in an inverted V over the fork. A straight hem wraps between the legs and reads as a nappy.
5. **Model what a pushed-out copy can't do.**
   - **Coat:** one continuous surface from collar to hem, built as superellipse rings (exponent about 2.35). Width, depth and front opening come from turnaround tables, and the sleeves are swept rings welded into the armhole loop. See `sc_coat.py` FORM/OPEN/SLEEVE.
   - **Skirts:** built with `skirt_weights`. Each front panel follows its own thigh, so knees don't punch through.
   - **Straps and belts:** rows projected onto the cloth, so the edges are straight and the ends square.
   - **Epaulettes, buttons and pockets:** take the weights of the coat under them (`WeightSource(coat)`), not their own. Stiff islands (fringe cords, pads, buttons) get one weight set each (`rigid_islands`).
6. **Weights.**
   - All cloth gets body weights (layers move together) and limit 4, normalised.
   - Run `smooth_weights` (8 passes) on modelled pieces, especially across clavicle/upperarm.
   - Bind hats, wigs, helmets and weapons 100% to one bone with `rigid`.
7. **Remove what can't be seen.** Full method, research and checks are in `_reference/rules/HIDE_COVERED_BODY.md`. For a fixed outfit, delete covered faces. For gear that changes in play, use body regions with `ShowMaterialSection`.
   - `trim_covered`: under-layer faces fully under an outer layer.
   - `hide_body`: skin under cloth (reach 7 cm, skirts 13 cm). Keep the legs under breeches and skirts as a cloth-coloured under-layer sunk 5 mm, so a stride shows cloth and never skin or a hollow leg.
   - Turn the throat under a neckcloth into cloth.
8. **Poses.** Run `clearance` and `poke_through` on 6 to 7 frames of every clip the game plays. Sit, wave, carry, run and the hero's special action are the ones that broke.
   - **Squished shoulder:**
     1. Clamp the clip's upper-arm roll to ≤ 90°. Turn the whole arm about the shoulder–wrist line, so the hand keeps its place.
     2. Smooth the coat weights at the shoulder.
     3. Make `corrective` shape keys for the posed frame. Drive them in C++ as a morph while that clip plays.
   - **Sinking pieces:** measure the share of epaulette vertices under the coat per clip. It must be 0.
9. **Materials.**
   - Run `uv_by_area` (1 UV unit = 10 cm).
   - Make the maps with `cloth_maps.py`.
   - Add `crease_ao` vertex colour, which the material multiplies with base colour.
   - **Material table per slot:** linear colour, roughness, metallic, map kind, tiles per UV unit, normal strength, occlusion and sheen (see `sc_puff_mats.py`). Wool roughness 0.86–0.88 with sheen 0.3; braid and brass are metallic 1, roughness 0.16–0.25.
   - Name slots so the game's C++ tint code does not catch them by substring.
10. **Export and import.**
    - **FBX:** no leaf bones, apply scale FBX_SCALE_ALL, smoothing FACE, tangent space on.
    - **Write to:** `<Game>/asset-library/Models/Original/SK_<Hero>/`. Textures go to `asset-library/Textures/Original/<Hero>/`. Then import into Unreal.
    - **UE import:** tick Import Morph Targets for correctives, Nanite off, re-run the material step after every re-import (it resets slots to grey), and flip green on the `_N` textures.
    - **Records:** add every file to `manifest.json` and `CREDITS.txt` (made by us, tool and script name).
11. **Review.**
    - Render front, side, back and 3/4, plus the play camera in game.
    - Take 12-frame strips of each clip.
    - Judge them yourself at full size, as a strict player would (no subagents unless the person asks).
    - Fix the biggest mismatch first.

## Failures already paid for (each is a check)
- **Capes, cloaks, hoods, long coat tails:** use the baked-cloth method in `_reference/CAPE_CLOTH_PIPELINE.md` (kit `_share/cape_cloth_kit.zip`, ExampleGame, approved 14 Dec 2026). Cloth that sits on the body (shoulders, collar, hood) rides the body's weights, never the per-frame-fitted cloth helpers, which shook at the neck.
- **Sleeve as a separate cylinder:** a black ring at the shoulder and a gap in motion. Sleeves are welded or come from the body.
- **Cut edge following the body's triangles:** reads as torn. Run `edge_smooth` on every hem.
- **Waistcoat between the thighs:** a nappy. Use an inverted-V front hem.
- **Breeches under coat skirts:** cut through on every stride. Trim them under the skirts and keep the under-layer.
- **Front skirt panels shared by both thighs:** the knee pierces the cloth. Each panel follows its own thigh.
- **Epaulette weights differing from the coat under it:** the sleeve swallows it in a wave. Copy the coat's weights.
- **Upper-arm roll of 116° in a clip, with no twist bone:** the sleeve top wrings and collapses. Clamp to ≤ 90° and add a corrective.
- **Coat as a pushed-out body:** shows muscle, groin and toes, however much you smooth. Model it from the turnaround.
- **Flat colour cloth:** reads cheap. Use wool or linen normals plus occlusion plus sheen.
- **Gold lace or braid at the same depth as the cloth:** z-fights. Keep at least 3 mm gap (see `depth-fighting`).
- **A different look for every review:** finish one hero fully, then reuse the method for the next. Seven characters from a primitive kit were all rejected.
- **Patching pushed-out layers for two rounds** (T-86): the reviewer still saw the superhero build, a codpiece hem and flat belts. The fix was a change of method: a measured turnaround, a modelled coat on a smooth muscle-free "dress form" kept 1.6 cm outside the body hull (`form_point(contain=0.016)`), and pieces laid on it.
- **Searching for a plugin.** The cause was the build method, not a missing tool.
  - MPFB: no period clothes, and switching to it means a new body, rig and clips.
  - OpenSew: not a game mesh.
  - Robust Weight Transfer: optional, never needed.
  - Sketchfab coats: no usable licence, or unrigged at 220k faces.
- **Rebuild that silently brought back the old coat:** the new path sat behind an env switch (`SC_COAT=new`). Make the good path the default.
- **Cloth maps too fine to read at play distance** (Puff v3–v5): judge them from the play camera. Raise normal strength and occlusion, or drop to fewer threads per tile, until the weave reads in game.
- **Still open after Puff v5 round 3:**
  - The epaulette slid onto the chest or arm at play distance. Plan: pin it in C++ to a point that follows the arm partway.
  - The armpit read as a balloon. Plan: a short Blender cloth sim on the armpit only, then bake.

  Start a new hero with those two built in.

## Where this came from (ExampleGame)
| Session | Dates | What happened |
|---|---|---|
| aa570790 | 22–30 Nov | Quaternius UBC + UAL picked by a search agent (CC0, head 1/6–1/7 of height, rigged, matching clips; Rocketbox rejected for modern clothes); `sc_human.py` v2 written (commit 0fe90e7) |
| 435863f9 | 26–27 Nov | T-86 clothes upgrade on pushed-out layers ("they could be a little better") |
| 3377c509 | 28–29 Nov | The turning point: turnaround → modelled coat `sc_coat.py`; "looks way better" |
| a0c8776a | 29 Nov | Same method for the General; fixed "pants above shirt" at the belly |
| 58e9c57b / 990c5313 | 1–2 Dec | ExampleGame v3 textured cloth and `sc_puff_tex.py` maps, v4 wig |
| d3b6ec7d | 2 Dec | T-140 v5: shoulder fix (roll clamp, coat weights, correctives), folds (commit a89041d) |

No session from another account was found: `.codex` has no ExampleGame hits, and `.gemini` could not be searched in full.

## Full description (for search)
Load before making, remaking or fixing clothes, costumes, uniforms, armour, hats or wigs on any rigged character in this folder (Blender to UE 5.8). The method that produced well-rigged, good-looking clothes on ExampleGame (accepted): an artist-made rigged base body, garments made from the body's own surface so they keep its weights, modelled pieces where anatomy shows, smoothed weights, rigid props on one bone, shoulder correctives, procedural cloth maps, posed checks. Includes the scripts.
