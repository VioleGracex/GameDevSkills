---
name: layered-2d-idle-animator
description: "Looping idle from one 2D illustration (layers, WebP)."
---

# Layered 2D Idle Animator (`layered-2d-idle-animator`)

Built from a proven home-screen pipeline. Produces **sharp, full 32-bit RGBA** animated WebPs and clean separated Unity-ready PNG layers — avoiding the `360×640` 256-color GIF trap and the jagged nearest-neighbor outline shimmer trap.

## Why It Beats Raw AI GIFs & Naive Mesh Warps
1. **Zero 256-color pixelation:** works from full 2K (`~1530×2720`) chroma-green PNG layers.
2. **Zero green halos & unbroken black outlines:** luminance-safe despill neutralizes green spill *without* destructive `MinFilter` alpha choking that shaves thin dark anime lineart.
3. **Zero outline pixelation / shimmering:** uses **true premultiplied-alpha bilinear sub-pixel interpolation** (never `np.round` nearest-neighbor snapping).
4. **Clean blinks:** builds a tight, feathered **dual-ellipse eye-only overlay** strictly around the eyelids (never a sloppy diff mask that grabs hair, nose, mouth, or green background).
5. **Independent prop & VFX motion:** crystal/weapon and magic swirl VFX float, tilt, and pulse separately above a steady hand.

---

## Step 1: Generate Clean Chroma-Green Layers (any image generator)
Generate on a **solid flat pure `#00FF00` chroma green** background at `resolution: "2K"`, `quality: "ultra_original"`:
1. **`body_clean`** — full character with head/horns/hair/outfit/hands/feet, **NO floating prop or swirl VFX**.
2. **`prop_only`** — weapon/crystal alone in the exact same position, **NO character, NO swirl VFX**.
3. **`vfx_only`** — magic swirl/aura rings alone in the exact same position, **NO character, NO crystal**.
4. **`blink_full`** — character identical to `body_clean` (1 px aligned) with **BOTH eyes closed in a calm blink**.

## Step 2: Key Layers & Render Smooth Bilinear Idle Animation
```powershell
S="<your skills folder>/layered-2d-idle-animator"

python "$S\scripts\key_and_animate.py" `
  --body body_clean.png `
  --blink blink_full.png `
  --prop prop_only.png `
  --vfx vfx_only.png `
  --layers-dir out\layers `
  --out-webp out\idle_smooth.webp `
  --verify-dir out\verify `
  --bust-strength 1.0 `
  --width 768 --height 1024 --frames 48 --fps 16
```

### Tunable Motion Flags
- `--bust-strength 1.0` — `0.0` = gentle torso breathing only; `0.5` = subtle; `1.0` = dynamic/slightly exaggerated gacha idle; `1.4` = very expressive.
- `--eye-box x0 y0 x1 y1` — normalized box (0..1) tightly enclosing both eyes for the dual-ellipse blink patch (default `0.452 0.098 0.568 0.125`).
- `--bust-center x y` — normalized center of chest/bust bounce envelope (default `0.525 0.275`).
- `--feet-y 0.92` — normalized Y below which heels stay **100% locked** (zero sliding).
- `--rigid-head-y 0.165` — normalized Y above which head + horns stay **100% rigid** (hair sway only fades in below the jawline so horns never bend or drift off the skull).

## Step 3: Automated Quality Gate + Eye Verification
```powershell
python "$S\scripts\verify_anim_quality.py" --input out\idle_smooth.webp --loop
```
Pass criteria:
- **Stray isolated pixels:** `max <= 15`
- **Chroma-green halo pixels:** `avg <= 25` (typically `< 1.0` with luminance-safe despill!)
- **Outline edge jitter:** lower = smoother sub-pixel outlines (compare against previous renders).
- **Loop seam delta:** `<= 8.0`
- **By-eye check (mandatory):** open `out\verify\verify_horns_clean.png`, `verify_blink_patch.png`, and `verify_smooth_mid.png` on a dark checkerboard to confirm zero halos, zero stray face pixels, and unbroken crisp outlines.

## Full description (for search)
Turn any 2D character illustration into a razor-sharp, flicker-free, transparent looping home-screen idle animation (animated WebP + clean RGBA layers) without pixelation, green halos, or nearest-neighbor outline shimmer. Covers: (1) any image generator chroma-green layer isolation (body+horns, weapon/prop alone, VFX swirl alone, closed-eye blink), (2) luminance-safe despill keying with zero destructive outline choke, (3) tight dual-ellipse eye-only blink patching, (4) true premultiplied bilinear sub-pixel warping (breathing, lagging chest bounce, hair/sleeve sway, grounded heels), and (5) automated outline-jitter, stray-pixel, chroma-halo, and loop-seam verification.
