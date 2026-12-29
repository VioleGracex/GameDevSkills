# Genre Blueprints for Unity & Unreal Engine Slices

Guidelines and formulas for building live, responsive game slices categorized by game genre.

---

## 1. Side-Scrolling Platformer / Metroidvania

### Camera & Framing
- **Unity**: Cinemachine 2D Virtual Camera with Framing Transposer. Soft Zone X: 0.1, Y: 0.2. Lookahead Time: 0.22s.
- **Unreal**: Orthographic SpringArm attached to Character. Enable Camera Lag (Lag Speed = 10.0), clamp pitch/yaw.
- **Platform Snapping**: Only adjust vertical camera target when landing or passing beyond the soft zone, so regular jumps do not lurch the entire world.

### Depth & Parallax Layer Stack
1. `Sky / Backdrop`: Parallax factor 0.05 - 0.10.
2. `Far Silhouette / Mountains`: Parallax factor 0.20 - 0.35.
3. `Midground Architecture`: Parallax factor 0.50 - 0.70.
4. `Playground Terrain & Props`: Parallax factor 1.0 (Physics colliders live here).
5. `Actors & Enemies`: Sits directly on the play plane.
6. `Near Foreground`: Darkened, slightly blurred foliage/pillars, parallax factor 1.25 - 1.40.

### Living Interactions
- Jump launch stretch + dust particles.
- Landing squash + screen shake (trauma = 0.08) + grass flatten.
- Wall-sliding sparks + wall-jump kickback.
- Breakables shatter into physics debris on impact.

---

## 2. Top-Down Action / Adventure (Zelda-Like, 3/4 Oblique)

### Camera & Sorting
- **Projection**: Orthographic 3/4 or shallow perspective (FOV 35°).
- **Y-Sorting (Critical)**:
  - **Unity**: Set `TransparencySortMode.CustomAxis` with axis `(0, 1, 0)`. Sprite pivots must be positioned at character/prop feet (ground-contact point).
  - **Unreal**: Translucent sort priority based on world Y/Z position, or 3D planes offset slightly along depth axis.
- **Canopy Fading**: Trees and roofs fade to 40% alpha via trigger volume when the character walks beneath them.

### Controls & Feel
- 8-way digital/analog movement with rapid acceleration (reaches max speed in ~0.08s).
- Rounded collision box around feet; slide smoothly along walls.
- Corner nudge: If the player hits a corner within 4-6 pixels of an open corridor, gently push them into the opening.
- Knockback impulse on taking damage + brief invulnerability flicker.

---

## 3. Isometric ARPG / Tactics

### Camera & Coordinate Projection
- **Projection**: True 2:1 dimetric orthographic (26.565° pitch angle) or classic 30° isometric.
- **Grid Mapping**:
  $$\text{Screen } X = (x - y) \cdot \frac{W}{2}, \quad \text{Screen } Y = (x + y) \cdot \frac{H}{2} - z \cdot \text{TileHeight}$$
- **Multi-Tile Sorting**: Break large buildings or cliff faces into vertical slices so units walking behind them occlude correctly.

### Living Interactions
- Hovered tile elevates slightly with a glowing border indicator.
- Selected character has a grounded circular pulse ring.
- Ranged projectiles arc in parabolic trajectories with grounded drop shadows beneath them.

---

## 4. Twin-Stick / Top-Down Shooter

### Camera & Aiming
- Camera target is the midpoint between the player character and the mouse/crosshair position:
  $$\text{CamTarget} = \text{PlayerPos} + (\text{CrosshairPos} - \text{PlayerPos}) \cdot 0.35$$
- Gives the player wide visibility in their aiming direction.

### Feedback Stack
- Muzzle flash sprite/light + shell ejection physics.
- Gun recoil kickback impulse pushed onto the character rig.
- Hit-stop: 3–5 frames of freeze when landing a killing blow.
- Persistent debris: bullet shells, blood splatters, and enemy husks remain on the ground decal layer.

---

## 5. 3D / 2.5D Arena & Action Slices

### Architecture
- **Character Controller**: Full 3D kinematic or Rigidbody movement.
- **Camera**: Cinemachine FreeLook or 3rd Person Follow behind player shoulder.
- **Lighting & Post**: Directional Key Light + Ambient fill + ACES tonemapping + subtle Bloom.
- **Impact Weight**: Big melee strikes trigger camera trauma shake (0.35) and frame freeze (`Time.timeScale = 0.02f` for 0.06s).
