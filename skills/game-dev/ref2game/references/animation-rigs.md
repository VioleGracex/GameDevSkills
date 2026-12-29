# Animation & Cutout Rigging Architecture

The bar is a finished, shipped indie game. No character or creature moves as a single rigid sprite.

---

## 1. Principles of Living Animation

1. **Every Actor Gets a Rig**:
   - The player character, enemies, interactive NPCs, and ambient animals must have articulated body parts.
   - Even small critters (birds, dogs, frogs) must articulate: head look, breathing torso, tail sway.
2. **Never Bob a Flat Sprite**:
   - Rotating or translating a single uncut sprite reads immediately as amateur.
   - Characters must walk by alternating limbs, planting contact feet, counter-swinging arms, and bobbing the torso.
3. **Far Limb Depth**:
   - Far arms and far legs sit behind the torso in the render order (`Actors_FarLimbs`).
   - Far limbs are tinted with the shadow ambient color (e.g. 20-30% darker) to create readable depth.
4. **Volume Preservation**:
   - When squash & stretch occurs on jumping or landing, horizontal and vertical scale must inversely balance:
     $$S_x \cdot S_y \approx 1.0$$
   - Launch: $S_y = 1.25, S_x = 0.8$
   - Landing: $S_y = 0.75, S_x = 1.25$
   - Recover to $(1.0, 1.0)$ via a 2nd-order damped spring.

---

## 2. Bone Hierarchy for 2D Cutouts

```text
ActorRoot (Transform + Controller + Rigidbody2D)
└── RigVisualRoot (Squash & Stretch Spring Anchor)
    ├── Torso (Vertical Step Bob)
    │   ├── Head (Inertia tilt & look-at)
    │   ├── NearArm_Upper -> NearArm_Lower -> Weapon / Hand
    │   └── FarArm_Upper -> FarArm_Lower (Tinted dark, Sorting Layer -2)
    └── Hips
        ├── NearLeg_Upper -> NearLeg_Lower -> NearFoot
        └── FarLeg_Upper -> FarLeg_Lower -> FarFoot (Tinted dark, Sorting Layer -2)
```

---

## 3. Foot Planting & Slide Prevention

A walk cycle reads as "gliding" or "sliding" when the foot moves relative to the ground while in contact:
- **Contact Phase**: When the foot touches the ground ($y = \text{ground}$), its position in world space must remain pinned while the hip moves forward over it.
- **Passing Phase**: The foot lifts off, swings forward, and extends toward the next contact point.
- **Cadence**: The walk cycle frequency must be proportional to horizontal ground speed:
  $$\omega_{\text{cycle}} = \frac{v_x}{\text{Stride Length}}$$
  `Ref2GameCutoutRig` dynamically scales cycle phase speed by velocity, ensuring the feet never skid.
