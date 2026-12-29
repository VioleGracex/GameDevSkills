# 2D Humanoid Anatomy & GIF Gate

Use this skill when generating, prompting, or reviewing **2D humanoid** character sprites, sprite sheets, and GIFs (`Idle`, `Walk`, `Run`, `Attack`, `Cast`, `Ultimate`, `Hit / Recoil`, `Death`).

> [!NOTE]
> **Humanoids Only:** These joint-limit, posture, and proportion rules apply to **humanoids** (two arms, two legs, upright spine/pelvis). **Non-humanoid creatures** (quadrupeds, dragons, slimes, floating/multi-limbed monsters) move differently and have their own anatomy — do **not** force humanoid ROM limits onto non-humanoid creatures.

---

## 1. Adapt Rules by 2D Art Style

| Rule | Chibi (2–3 Heads Tall) | Full / Realistic 2D (6–8 Heads Tall) |
|---|---|---|
| **Proportions** | Large head (1/3–1/2 height), short torso, stubby limbs; keep head-to-body ratio locked across every frame. | Natural 6–8 head proportions; keep limb lengths, shoulder width, and hip-to-knee ratios locked. |
| **Shoulder & Clavicle** | Simplified shoulder pivot; allow slightly higher cute/expressive arcs without detaching the arm. | Raise shoulder/clavicle naturally when arms lift above 30°; avoid "pinned/dislocated" shoulders. |
| **Joint Bends** | Keep elbows/knees bending in the anatomically correct direction; avoid rubber-hose bends. | Respect natural hinge limits (no backward elbows/knees, no broken wrists or twisted ankles). |
| **Silhouette & Readability** | Exaggerate pose clear of the big head/hair/horns so limbs don't vanish behind the head. | Keep clean negative space between torso, arms, and weapon; avoid tangents. |

---

## 2. Core 2D Movement & Anatomy Checks

1. **Believable Weight & Grounding:**
   - Feet plant cleanly on the ground line during `Idle`, `Walk`, `Run`, and `Attack` without unnatural ice-skating/sliding.
   - Center of mass shifts naturally over the support foot (wind-up → contact → follow-through).
2. **Weapon & Prop Logic:**
   - Hands wrap around the hilt/grip cleanly (no weapons floating or stabbing through the palm).
   - Blades, staves, shields, capes, horns, and hair never clip through the character's own head, torso, or arms.
3. **Consistent Identity Across Frames:**
   - Outfit, colors, horns, hair, and weapon stay identical to the character reference across every frame (no morphing or disappearing accessories).

---

## 3. GIF & Sprite-Sheet Boundary Rules

1. **Internal Body Kinematics Only (No Baked-In External VFX):**
   - **Keep inside the character clip:** body recoil, head snap, squinted/wincing expression, defensive stance, footwork, hair/cape motion, weapon swing arc (a thin 2–3 frame blade swoosh is fine), and death collapse/embers.
   - **Exclude (spawn as separate layers in engine):** hit sparks, enemy slash marks, incoming projectiles, screen shake, white/red hit-flash tints, floor tiles, and big skill pillars/explosions/summons.
2. **Zero Frame-Edge Clipping (Critical):**
   - Every frame must leave empty margin on **all four sides** (top, bottom, left, right).
   - Raised swords, leaping attacks, wings, tails, and hair must **never** touch or get cut off by the canvas edge — zoom out the framing instead of cropping.
3. **Clean Loops:**
   - Looping clips (`Idle`, `Walk`, `Run`) must transition smoothly from last frame back to first frame without a visible snap or teleport.

---

## 4. Quick Pass / Reject Gate

- **REJECT & REGENERATE** if any frame shows:
  1. Backward joints, detached limbs, or weapon clipping through body/palm.
  2. Any part of the character or weapon cut off at a canvas edge.
  3. External hit sparks, enemy attacks, or background floor baked onto the character.
  4. Proportions drifting between Chibi/Realistic or outfit/colors changing mid-clip.
