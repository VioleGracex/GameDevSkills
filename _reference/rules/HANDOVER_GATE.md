# Handover gate: a lane does not stop until the game passes all eight

Person's rule, 14 Dec 2026: "make sure they do not stop unless check for flickering, low poly assets, bad controls, bad animations, clipping, level or gameplay that would last 2 minutes no more than 3, good vfx, good ui".

Before a lane ends a turn on a game it changed, it checks all eight below in the running game, fixes every fail it finds, and checks again. It reports one line per item: PASS, or FIXED + what, or a limit it cannot fix with the reason. "Not checked" is not allowed on a handover.

Every still taken as proof follows the `evidence-shots` skill (worst frame, angle per fault, long lens, what must be in frame).

**READY means the code is built, not that version 1 passed.** On a new game the report's first line also gives the v1 gate's state: `V1 GATE: PASS`, or the milestone reached and how many items are open (`python _tools/v1_gate.py <Game> milestone`). DeepEndDuty was handed over as READY while milestones 5 to 7 had never been checked.

| # | Check | How (from the real game, free camera or play camera) | Fails when |
|---|---|---|---|
| 1 | **Flicker** | `_reference/rules/FLICKER_PREVENTION.md` section 4: 30-frame pan through `_tools/shimmer/pan_flicker.py`, plus `shimmer_scan.py` on a held shot | over 2% popping, any same-depth faces fighting, a light pulsing |
| 2 | **Low-poly / placeholder assets** | full-size stills of every asset the camera gets near | visible facets on curves, grey boxes, engine shapes, stretched or blurry textures |
| 3 | **Controls** | real key, mouse and pad input through the PlayerController (CLAUDE.md "Controls and input") | wrong move direction, an inverted camera, mouse speed off 0.05°/count, a prompt key that does nothing, stuck input after pause or restart |
| 4 | **Animation** | 12 frames at 30 fps of each move and transition, judged full size (human-anatomy skill) | snaps, foot slide, stretched arms, T/bind pose, limbs through the body, frozen last frame |
| 5 | **Clipping** | the fast-tapping test for a long held item (`MOTION_AND_CONTACT.md` 5b); stills at every pick-up, hand-over, death, dropped item, broken support, prop, wall and camera spot | anything passing through a solid, floating or sunk props, a weapon or body through the ground, a wall or another body, camera inside geometry |
| 6 | **Length** | one full play from title to win, timed | far off the length the design brief names (Parsewave games: 2 to 3 minutes) |
| 7 | **VFX** | stills of every hit, break, pickup and win | an action with no effect, an effect with no cause, a full-screen effect, white or grey failed material |
| 8 | **UI** | `_reference/rules/UI_RULES.md` checks at 1080p and 720p | overlap, text touching edges, values that snap, contrast under 4.5:1, generic cards |

This gate replaces "one quick look per fix" for the end of a turn. It is still no autoplay (autoplay only to close the v1 gate, before submission, or when the person is away) and no screen recording: capture inside the game.
