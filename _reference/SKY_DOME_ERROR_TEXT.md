# Sky dome shows engine warning text / goes black

Seen in DeckOfDrownedStreets, 29 Nov 2026.

## What it looks like
- The editor shows engine warning text tiled across the sky.
- Or the sky renders plain black, when before it was blue with stars.

## Causes (check in this order)
1. **The custom HLSL node failed to compile.** In a Custom material node, `//` comments out the rest of that line.
   An edit put a comment in the middle of a line (`float3 horizon = ...; // note  float3 mid = ...; float3 top = ...;`),
   so `top` was never declared, the shader failed, and the sky fell back to black or the error material.
   - Fix: put every comment on its own line, or only at the very end of a line with nothing after it.
   - Check: search the log for `Failed to compile` / `[SM6]` errors naming M_Sky.
2. **`is_sky` was turned off on the sky material.** The dome then renders black.
   - Fix: keep `is_sky = True` on M_Sky (content script). Never turn it off to "fix" the warning text.
3. **The shader was still compiling.** At 100% CPU (other games building), a shot at 6 to 40 s shows a broken sky.
   - Check: take screenshots with `-DDShotAt=150`, so the new material has compiled. Don't judge earlier frames.
4. **The warning text appears when the camera leaves the dome.** A free or ejected editor camera, or a dome
   smaller than the view, leaves the dome not covering the view. The game dome follows the camera (scale 3000);
   in play it never shows.

## Before calling a sky edit done
- `grep "Failed to compile" <log>` is empty.
- `is_sky` is still True.
- One shot at DDShotAt=150 shows the sky: night colours, moon and stars, no text.

## Night, not sunset
An orange horizon, cloud undersides lit warm from below, or a warm fog directional-inscattering colour all read as
sunset. For night, keep all three cool blue-grey, e.g.:
- horizon (0.12, 0.13, 0.20)
- cloud underside (0.15, 0.15, 0.21)
- fog inscattering (0.12, 0.14, 0.2)
