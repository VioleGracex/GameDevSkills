# Unity Engine Reference Architecture

Guidelines for building live, playable game slices inside Unity (Unity 2021, 2022, and Unity 6).

---

## 1. Directory Structure

All slice assets are organized under a dedicated root folder to prevent cluttering existing project assets:

```text
Assets/Ref2Game/
├── Art/
│   ├── Sprites/             # Generated & sliced PNGs (with companion .meta files)
│   ├── Backgrounds/         # Parallax depth bands
│   └── Materials/           # Sprite / URP materials
├── Scripts/                 # C# controllers, rigs, and juice bus
├── Prefabs/                 # Player, enemies, reactive props, HUD
├── Scenes/                  # Ref2Game_Slice.unity
└── Resources/ (or Audio/)   # SFX triggers
```

---

## 2. 2D Pipeline Specifications

### Sorting Layers Hierarchy
Enforce strict depth ordering to prevent visual pop-through:
1. `Background_Sky` (Order -100)
2. `Background_Far` (Order -80)
3. `Background_Mid` (Order -60)
4. `Background_Near` (Order -40)
5. `Play_Terrain` (Order 0)
6. `Actors_FarLimbs` (Order 8)  ← Darkened far arm/leg
7. `Actors_Body` (Order 10)     ← Torso, head, near limbs
8. `Foreground_Props` (Order 20) ← Grass, lanterns, signs
9. `VFX_Particles` (Order 30)   ← Dust, sparks, muzzle flashes
10. `UI_HUD` (Order 100)        ← Health, ammo, counters

### Sprite Import Standards
Always run `scripts/prep_texture.py <image> --unity-meta --ppu <PPU>`:
- **Pixel Art**: Filter Mode = **Point (no filter)**, Compression = **None**, Wrap Mode = **Clamp**.
- **Painterly / HD 2D**: Filter Mode = **Bilinear**, Compression = **Normal Quality**, Alpha is Transparency = **True**.
- **Edge Bleed**: Ensure `prep_texture.py` extends RGB color into transparent pixels to avoid black fringe halos around sprites.

### Rigging & Articulation
Never bob or stretch a single flat sprite to fake a character action:
- Cut the character into parts: `Torso`, `Head`, `UpperArm`, `Forearm`, `UpperLeg`, `LowerLeg`, `Weapon`.
- Assemble as child GameObjects under a common `RigRoot`.
- Attach `Ref2GameCutoutRig`:
  - Alternates leg swing on sinusoidal phase linked to horizontal velocity.
  - Counter-swings arms.
  - Automatically tints `Actors_FarLimbs` with ambient shadow color.
  - Restores squash & stretch via critically damped springs.

---

## 3. 2.5D and 3D Pipeline Specifications

When the reference is 2.5D (diorama, isometric, or 3D arena):
- **Camera**: Perspective FOV 45-60° or Orthographic.
- **Lighting**:
  - Main Directional Light matching the key light direction from the Style Bible.
  - Ambient Color matching shadow fill from the reference.
- **URP Post-Processing Volume**:
  - **Bloom**: Threshold 0.9, Intensity 0.8, Scatter 0.7.
  - **Color Adjustments**: Contrast and Saturation matched to `study.py` palette.
  - **Tonemapping**: ACES or Neutral.

---

## 4. Unity MCP Automation Workflow

If the `unity` MCP server is connected:
1. `create_scene`: Create `Assets/Ref2Game/Scenes/Ref2Game_Slice.unity`.
2. `create_script`: Generate any custom logic needed for the slice.
3. `create_gameobject` & `set_transform`: Build the level geometry and spawn points.
4. `add_component`: Attach Rigidbody2D, Colliders, PlayerController, and CameraFollow.
5. `capture_game_view`: Take a native high-resolution frame of the scene during Play mode to feed directly into `compare.py` for the Fidelity Critic!
