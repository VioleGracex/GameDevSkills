---
name: ground-check
description: "Props planted in the ground: floating, sunk, tilted or clipping plants, poles, rocks, stalls; dropped weapons and corpses. Load before placing props or writing drop and death code."
---

# Ground check: planted, not placed, and nothing loose clips

Two parts: **placed things** (the map, below) and **loose things and bodies** (the running game, last section).

> Part of the world-logic check (`world-logic` section 4b, gate item WD-11). Load that skill when judging a whole level; this one holds the tool, the numbers and the fixes.

A prop reads as real when its base meets the ground the way its weight and purpose say. "The lowest point touches" is not
enough: a barrel on a slope touches on one side and hangs on the other, and a pole at depth 0 looks set down by hand.

## Dependencies
- Unreal 5.8 with the Python plugin; the script finds the project and goes through `heavy_lock.py` by itself, and waits if that
  project's code is being built. The project needs its C++ built.
- `world-logic` (why is it here, what holds it up), `depth-fighting` (flat pieces near the ground), `evidence-shots` (proof frames).

## Quick start
```
python .claude/skills/ground-check/scripts/ground_check.py <Game> --map L_Name --shots 8
```
Writes `<Game>/_work/ground_check/<map>.md` (worst first, with the fix), `<map>_map.jpg` (from above), `<map>_shots.jpg`
(close, low camera). Read-only. Exit 0 clean, 1 faults, 2 not measured.
- `--apply` lowers the objects whose only fix is "lower N cm" and **saves the map**. Only when no one else has that map open; commit first.
- `--kinds my.json`: the game's own names, `[["pole", "gnomon|beacon"], ["rock", "shale"]]` (kinds of the table; "stand" is barrels and stalls, "flat" is rugs). Needed when names say nothing.
- `--map SELFTEST` on any project checks the checker on a small level with known answers. Run it after changing the script.
- Objects spawned by code at run time are not in the map: apply the rules below in that spawner, and watch it in the running game with the kit in the last section.

## Planting rules (what the script measures)
| Kind | Gap allowed under any side | Depth in the ground | Never deeper than |
|---|---|---|---|
| tree, palm | 0 | 4 cm or more on the lowest side, root flare still showing | 12% of its height |
| pole, post, lamp, fence, column | 0 | 5 cm or more on the lowest side | 25% |
| rock | 0 | 8% of its height, at least 3 cm | 50% |
| plant, grass, cactus | 0.5 cm | 1.5 cm | 30% |
| barrel, crate, stall, statue | 1.5 cm | rests on the surface | 15% |
| rug, tile, path disc | 2 cm | on the surface, tilted to it | top must stay above the ground |

## What the eye checks (the script cannot)
- **The joint line is broken up:** a bare hard line where a trunk or pole enters the sand still looks pasted on. Add what the ground
  would do there: a small mound or drift on the windward side, a few stones, a grass ring, darker soil or a dirt decal. Heavy objects press in a little.
- **Lean:** trunks and poles stand upright on a slope (the ground is cut or raised for them); plants may lean toward light; barrels,
  rugs and tiles follow the surface. Repeated copies vary in turn, size (0.9 to 1.15) and lean (up to 4 degrees).
- **Contact shadow:** a dark soft edge under it. No shadow at all makes a grounded prop look like it floats.
- **Room:** crowns, awnings and ropes do not cut into neighbours, and nothing stands on the path or on a play tile.
- **It could be there:** a palm by water, not in rock; a lamp post beside the path, not in it.

## Workflow
1. Run it. Read `_map.jpg` first: a whole colour cluster is one broken placement rule, not many faults.
2. Open `_shots.jpg` at full size and judge the joint line with the list above.
3. **Fix the rule that placed them** (scatter code, layout script), then rebuild the map. Move single objects only when placed by hand.
   - Trace down from **several points round the real base**, never only the pivot; lower to the lowest hit plus the depth in the table.
   - Difference across the base over 15 cm for a resting object, or lowering would bury too much: move it, level the ground, or give it a footing.
   - Flat pieces: align to the ground normal.
4. Run again until 0 faults, then one play-camera frame.

## Verdicts
FLOAT whole base in the air · EDGE one side in the air (slope or cliff) · SUNK too deep · SWALLOWED flat piece under the ground ·
SHALLOW touches but is not planted · NO GROUND nothing under it · PIERCED another object stands inside its base ·
HELD? off the ground but touching something: look whether that thing would hold it (a lamp on a wall is fine).

## Common mistakes
- **Reporting counts as faults.** On the desert board (25 Dec) none of the 10 worst marks looked wrong: leaves over stones, tent decks set in sand, and `Flags` were flagstones, not flags. Look at the pictures first.
- **Trusting 0 faults from a one-point trace or a bounding box.** The box of a palm is its crown; the base is a 30 cm trunk.
- **Curing EDGE by sinking the object deep.** The list says "level the ground" when that would bury it.
- **Ground without collision** gives NO GROUND everywhere. Fix the ground's collision, not the props.
- **Reading the counts without the "Not checked by design" line** at the end of the list: a prop with "water" in its name is skipped.

## Loose things and bodies (person's rule, 26 Dec; every game)
An item with **no owner** is one nobody holds or carries any more: the weapon of an enemy that just died, a hat knocked off, the mug on
a table that breaks. While it was held or stood still, something else kept it out of walls. From that moment nothing does, so it
clips, sinks or hangs in the air unless the game takes care of it.

**Who checks what**
| Moment | Rule | Check |
|---|---|---|
| Any clip near a wall, prop, slope or another character | `MOTION_AND_CONTACT.md` 6 | gate MX-1 and CL-9 (frames), `body-wall` |
| Falling, dying, lying dead, on another corpse | `MOTION_AND_CONTACT.md` 6, "Falls pick a free side" | gate CL-10 (frames) + the kit: `corpse-*` |
| An item loses its holder or its support | the table below | gate CL-12 (frames) + the kit: `loose-*` |

**What must happen**
| It loses its owner because | Do this |
|---|---|
| the holder dies, is disarmed or lets go | `Drop()` in the frame the fingers open, not at the end of the death clip: it leaves the hand, clears a wall it was held into, falls, bounces a little, lies flat |
| the table, shelf (or its bracket), crate or cart under it breaks, burns, is pushed or hidden | `ReleaseOnTop(Support)` just BEFORE, so everything on it falls, also what stands on those things |
| the body it lies on dissolves, sinks or is pooled | the same: it falls to the ground, or leaves together with the body |
| the holder leaves alive (door, vehicle, despawn) | the item goes along; never left hanging |
| it is attached to something that dies (lantern on a cart, arrow in a body, shield on a back) | decide per item: it stays on and follows the bone, or it is dropped. An arrow stays in the body |

- **It must be able to fall:** Movable, one body, simple box or convex collision that fits (a long weapon: 2 or 3 hulls, not one fat box). No collision = it can only clip.
- **It hits everything the viewer sees as solid:** ground, walls, props, other loose items, the dying body, corpses, the player while it falls. Once flat and still it stops blocking feet.
- **It leaves with a cause:** picked up, sinks, dissolves with the body; `Forget()` first. A cap, oldest out of view first, pooled.
- **It sounds:** one landing sound that fits the material.
- **Never cure it by** switching its collision off, hiding it at death or gluing it to the dead hand while the hand goes through the floor.

**The kit** (`_shared/LooseItems/README.md`, about 10 minutes): `python _tools/stamp_kit.py <Game> <Prefix> LooseItems`. It does the
dropping and watches items and dying bodies every frame. Fix every `QA-VIOLATION loose-*` and `corpse-*` line.

**Situations to provoke** (free camera, 12-frame strip from the loss to lying still, `evidence-shots` angles: low, along the ground):
1. holder dies in the open · 2. with the weapon against a wall · 3. in a corner or doorway · 4. on stairs or a slope · 5. at an edge or beside water ·
6. beside the living player and beside a second enemy · 7. onto a corpse · 8. three die together and their weapons pile up ·
9. the support breaks with items on it, and with items on those items · 10. the support is pushed or carried away.

**What only the eye sees:** the item turns or jumps in the frame it is let go; lies on its edge; stands balanced on its tip; a two-handed
weapon still stuck to the other hand; cloth, straps and scabbards left in the air; the landing sound late or missing.

## Full description (for search)
Load before placing, scattering or judging plants, trees, palms, poles, posts, lamps, fences, rocks, barrels, stalls, statues, rugs or path tiles in any map in this folder, and before any code where a character dies, drops or loses a weapon, or a table, shelf, crate or cart that holds things breaks, moves or disappears. Also whenever something clips, floats, stands on one edge, sinks, is swallowed by the ground or stands inside another prop or a body. One command measures the real base of every placed object against the ground under it, draws a map from above, lists the worst first and photographs them close up. Holds the planting rules per kind of object and the fixes.
