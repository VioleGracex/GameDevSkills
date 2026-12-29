> **Layout first (13 Dec):** the fade is a repair. Lay out the level by `_reference/rules/CAMERA_SPACE_LAYOUT.md` so it is rarely needed; a fade running all the time on a main path means the layout is wrong.

# Camera occlusion fade (soft see-through hole)

Use this for props and boxes the hero walks behind, whenever it fits the game. Walls still push the camera in.
It was first used in ChalklineClimb (Nov 2026) after the person asked for it.

## Scope: what fades and what never fades (user rule, 30 Nov 2026)
- **Fades:** objects you walk behind inside the play space: props the player carries or places, loose boxes, crates, trees, pillars and columns, lantern posts, statues, small cabinets.
- **Never fades:** walls, floors, the level's outer shell, room walls, big structures such as shelves the hero walks along. Seeing through these shows the next part of the level or the outside of the map. These keep blocking the camera, so the spring arm still pushes in (`bDoCollisionTest = true`).
- How it works: fadeable things ignore `ECC_Camera`, so the boom passes them, and they carry a `Fade` tag (props are matched by class). The fade sweep runs on `ECC_Visibility` and only acts on those. Everything else blocks the camera as normal.
- The first version faded every hit and turned the arm's collision off. The camera then left the map and cut holes in walls; the person rejected it.

## When it fits
- Third-person games where walls, boxes, shelves or props often come between the camera and the hero: dioramas, rooms, platformers, cluttered interiors, stacking games.
- Not for open fields with almost no occluders. Not where the camera never meets geometry (fixed side view, top-down with no roofs).
- A real wall at the edge of the world (the room boundary, a cliff) is still handled by placing the camera well. The fade is only for props and loose boxes *inside* the play space, never walls.

## What it looks like
- A round hole along the line from the camera to the hero, about 70 to 80 cm wide.
- Its edge is dithered, so it reads soft rather than cut out.
- It fades in and out over about 0.25 s.
- Only pixels in front of the hero are cut. The floor the hero stands on is never cut, and shadows stay whole.

## How it is built (UE 5.8, C++ only)
1. **Master materials** (every master used by fadeable things; ChalklineClimb does both M_Tri and M_Flat) (`ChalklineClimb/Tools/ue_materials.py`, search `SeeThroughFade`):
   - Set the blend mode to Masked.
   - Add 4 scalar parameters, `use_custom_primitive_data` on, indices 0 to 3: `FadeAmt`, `HeroX`, `HeroY`, `HeroZ` (default 0, so everything else stays opaque).
   - Add one Custom HLSL node into Opacity Mask. It takes the distance from the pixel's world position to the camera→hero segment, applies `smoothstep(R*0.55, R, d)`, keeps the pixel when `t > 0.97` (behind the hero), applies `lerp(1, mask, Fade)`, and dithers with interleaved gradient noise on `Parameters.SvPosition`.
   - Put `#if SHADOW_DEPTH_SHADER return 1.0; #endif` at the top so shadows stay whole.
   - `MaterialExpressionDitherTemporalAA` and `MaterialExpressionShadowPassSwitch` are not exposed to Python in 5.8. Do both inside the HLSL instead.
2. **Hero tick** (`ChalklineClimb/Source/ChalklineClimb/Private/CCChalk.cpp`, `UpdateFade`):
   - Keep `Boom->bDoCollisionTest = true`. Fadeable props and boxes ignore `ECC_Camera`.
   - Each frame, sphere-sweep (radius about 22) from the camera to the hero on `ECC_Visibility`, ignoring the hero and anything it carries.
   - For each hit, use the visible mesh: a hidden child collider maps to its attach parent. Keep only prop actors and components tagged `Fade`. Skip the hero's current floor component.
   - Keep a `TMap<TWeakObjectPtr<UPrimitiveComponent>, float>`. Ease each value toward 1 while the component is hit and toward 0 after (`FInterpConstantTo`, speed 4).
   - Write `SetCustomPrimitiveDataFloat(0, v)` and `SetCustomPrimitiveDataVector3(1, HeroLocation)`. Drop the entry once it reaches 0.
3. The first launch after the material change compiles shaders for about 40 s. Shots taken before then show grey default materials.

## Checks
- Stand still behind a column at 8 camera headings: the hero is readable within 0.3 s at each one, and the hole eases in and out without flicker while the camera turns slowly.
- A tall or wide blocker close to the lens: the hole covers the whole hero from head to feet, not only the chest.
- Walk the hero behind the tallest box: you see a soft round hole, the hero is fully visible, and there is no hard cut or flicker.
- Back the camera into a wall: the camera moves in, and no hole ever opens in the wall.
- Stand on a prop with the camera low: the floor under the hero is never cut.
