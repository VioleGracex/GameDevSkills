# Game Feel, Juice & Reactive World Systems

A scene reads as a "static postcard" if the camera never travels, movements are isolated loops, and the player leaves no trace. This reference defines the systems that make a game slice feel alive.

---

## 1. Character Feel Tuning (The Numbers)

Never design a jump by guessing raw force. Calculate jump physics from **desired jump height ($h$)** and **time to apex ($t$)**:
$$\text{Gravity } g = \frac{2h}{t^2}, \quad \text{Initial Velocity } v_0 = g \cdot t = \frac{2h}{t}$$

| Mechanic | Purpose & Formula | Shipped Bar |
|---|---|---|
| **Coyote Time** | Jump remains valid for 100–150ms after walking off a ledge | Player never feels robbed of a late jump press |
| **Jump Buffer** | Jump press within 100–150ms before landing triggers on impact | Early jump inputs are never dropped |
| **Variable Jump** | Releasing Jump early multiplies gravity by 2.0x–2.5x | Allows both snappy short hops and high leaps |
| **Apex Hang** | Cuts gravity by 50% when vertical speed $\|v_y\| < 1.2$ | Gives player generous air-time to aim landings |
| **Fast Fall** | Multiplies downward gravity by 1.5x–1.8x | Jump feels punchy and responsive, not floaty |

---

## 2. Dynamic Camera System

1. **Forward Focus (Lead Distance)**:
   - Camera smoothly offsets ahead of the player in the direction they are facing or moving.
   - Allows the player to see oncoming obstacles and enemies before running into them.
2. **Critically Damped Spring Follow**:
   - Camera follows with a damping ratio $\zeta = 1.0$ (SmoothDamp). Eliminates rubber-banding overshoot.
3. **Parallax Movement**:
   - The playable world must be wider than one screen. When the camera travels, distinct depth layers move at different rates, turning 2D planes into an immersive space.
4. **Trauma-Based Screen Shake (Eiserloh Model)**:
   - Events add Trauma $T \in [0, 1]$. Trauma decays linearly over time:
     $$\text{Shake Amplitude} = \text{MaxOffset} \times T^2 \times \text{PerlinNoise}(t)$$
   - Squaring trauma ensures subtle rumbles feel gentle, while big hits feel explosive and settle rapidly.

---

## 3. Hit-Stop (Impact Freeze)

On significant impacts (stomp on enemy, taking damage, landing from a high fall):
- Freeze or slow engine time to 2% for 40–90 milliseconds (`Ref2GameJuice.HitStop`).
- Player and target freeze mid-frame while camera trauma triggers.
- Gives attacks weight and physical presence.

---

## 4. Reactive World Props

Every entity the player touches must acknowledge their presence:
- **Grass & Bushes**:
  - Attached with a 2nd-order spring. When the player walks through, the prop bends in the direction of motion, then oscillates back and settles.
- **Hanging Lanterns, Banners & Signs**:
  - Act as pendulums. Bumping the sign adds rotational impulse; ambient wind adds a gentle periodic sway.
- **Planks & Platforms**:
  - Dip downward slightly when landed upon, then spring back to resting height.
