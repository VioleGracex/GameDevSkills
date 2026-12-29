# 2D Tile & Frame Checklist (Judge Every Tile Full Size)

Always judge against **both** the character's declared `species` profile (`species_profiles.md`) **and** its `style` (`exaggerated_cartoon`, `monstrous_zombie`, `anime_stylized`, `chibi`, `pixel_art`, or `realistic`).
Do **not** flag intentional stylization — e.g., giant/hulking humans, hunched zombie posture, oversized hands/weapons, or chibi head-to-body ratios — unless it drifts inconsistently across frames.

| Check | Fails when |
|---|---|
| **Frame margins** | Any pixel of the character, weapon, wing, tail, or hair touches or gets cut off by a canvas edge (all 4 sides must keep empty margin). |
| **Grounding & weight** | Feet/paws/base sink below or float above the ground line during grounded poses (`idle`, `walk`, `run`, `attack`), or slide unnaturally between frames. |
| **Species anatomy** | Joint bends, leg type (e.g. digitigrade vs plantigrade), limb count, wing membrane, tail wave, or slime volume violates the species profile. |
| **Anchors & layering** | Detached limbs/wings/tails/horns, weapon floating away from palm, or blade/cape/wing clipping through the torso or head. |
| **Identity consistency** | Outfit, palette, horns, scars, emblems, limb count, or weapon design morphs, swaps sides, or vanishes between frames. |
| **Proportions** | Head-to-body ratio (especially Chibi vs Full) or limb length drifts noticeably across frames. |
| **External VFX baked in** | Hit sparks, enemy slash marks, projectiles, floor tiles, screen shake, or big skill pillars are baked onto the character clip instead of spawned by the engine. |
| **Loop continuity** | Looping clip (`idle`, `walk`, `run`, hover) visibly snaps/teleports from last frame back to first frame. |
| **Silhouette readability** | Key limbs or weapons merge into the head/torso creating confusing tangents; action does not read at a glance. |
| **Timing & settle** | Attack/cast/hit clips end abruptly without settling back to neutral (unless it's a `death` clip). |
| **Pixel art: grid** | Mixed pixel sizes, half-clear pixels, stretched or rotated sprites, a palette that changes between frames. Run `pixel_check.py`. |
| **Pixel art: head and view** | The head jumps sideways between frames, or the view flips front, side, front while walking. See `pixel_animation.md`. |

## Short Label Words That Read Well on Red-Pen Callouts
`EDGE CLIP`, `FLOATING`, `SINKING`, `FOOT SLIDES`, `CLIPPING`, `NO CONTACT`, `WRONG BEND`, `LIMB COUNT DRIFT`, `WING DETACHED`, `TAIL KINK`, `VOLUME DRIFT`, `RUBBER METAL`, `IDENTITY DRIFT`, `HEAD RATIO DRIFT`, `BAKED VFX`, `LOOP SNAP`, `ARM HIDDEN`, `NOT SETTLED`, `MIXELS`, `SOFT PIXELS`, `STRAY PIXELS`, `HEAD SNAPS`, `TURN FLICKER`, `BOILING`, `STUCK MID-STEP`, `ALL IN STEP`.

In the `.md` fix list, include: **fault #, short label + what is wrong, exact tile/frame, and what fixed looks like.**
