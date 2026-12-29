# Unreal Engine Reference Architecture

Guidelines for building live, playable game slices inside Unreal Engine (UE 5.0 - 5.5+ and UE 4).

---

## 1. Directory Structure

All slice assets are organized under a dedicated folder inside `Content/`:

```text
Content/Ref2Game/
├── Art/
│   ├── Sprites/             # Imported sprite textures & Paper2D assets
│   ├── Backgrounds/         # Parallax layer planes
│   └── Materials/           # M_Ref2Game_Sprite, M_Ref2Game_Lit
├── Blueprints/              # BP_Player, BP_Camera, BP_GameMode, BP_ReactiveProp
├── Effects/                 # Niagara systems (NS_Dust, NS_HitSparks)
├── Maps/                    # Ref2Game_Map.umap
└── UI/                      # WBP_HUD.uasset (UMG Widget)
```

---

## 2. 2D / 2.5D Pipeline Specifications (Paper2D / PaperZD)

### Texture Import & Settings
- **Pixel Art**:
  - `Mip Gen Settings`: `TMGS_NoMipmaps`
  - `Filter`: `TF_Nearest`
  - `Texture Group`: `UI` or `2D Pixels (Unfiltered)`
  - `Compression Settings`: `TC_EditorIcon` or `TC_Default`
- **HD 2D / Painterly**:
  - `Filter`: `TF_Bilinear` or `TF_Default`
  - `Alpha Coverage`: Masked or Translucent material domain.

### Camera & Spring Arm
- Attach a `SpringArmComponent` to the character root:
  - `bDoCollisionTest`: `false` (for 2D side or top-down views).
  - `bEnableCameraLag`: `true`, `CameraLagSpeed`: `8.0` to `12.0`.
  - Orthographic Width tuned to match the reference composition framing.

---

## 3. 3D Pipeline Specifications

When the reference represents a 3D scene:
- **Character Movement Component Tuning**:
  - `Max Walk Speed`: 600.0 cm/s
  - `Jump Z Velocity`: 750.0 cm/s
  - `Air Control`: 0.35
  - `Braking Deceleration Walking`: 2048.0 (instant snappy stops)
- **Lighting & Post-Processing**:
  - Directional Light angle & color temperature matched to Style Bible key light.
  - SkyLight intensity matched to shadow fill.
  - PostProcessVolume: Color Grading (Color Saturation, Contrast, Gain) aligned with `study.py palette`.
- **Camera Shake**:
  - Inherit from `UCameraShakeBase` with Perlin Noise oscillators (pitch, roll, X, Y) for trauma decay.

---

## 4. Python Editor Automation

Unreal Engine includes an embedded Python environment. Run:
```bash
py "Content/Ref2Game/Ref2GameSetup.py"
```
Or execute through the Unreal Editor Output Log window. The script creates folders, runs AssetImportTasks, and configures texture flags without manual clicking.
