# Pixel animation: making and judging moving sprites

Walk and run of a person: use the skill `gait-color-check` (coloured limbs, measured). This page is for everything else and for putting clips into a game.
**[own]** = learned on a farm game in 2026. Sources at the end.

## Order of work
1. Write one line: who moves, why, how it feels. 2. Key poses as flat silhouettes. 3. Timing with only the keys: does it already read? 4. Breakdowns, then in-betweens. 5. Hair, cloth, tail, one or two frames late. 6. Check, then look at it **in the game**, at game speed.

## Frames and time (starting values)
| Clip | Frames | Time | Remember |
|---|---|---|---|
| Idle, breathing | 2 to 6 | 150 to 400 ms each | Chest and shoulders move 1 pixel, feet never. Head a frame later. Blink apart from the breath, every 2 to 6 s |
| Walk | 8 (6 to 16) | about 80 ms, or by distance walked | Frame from **distance**, not from time: feet cannot slide |
| Run | 6 to 8 (up to 16 by distance) | 60 to 80 ms | Both feet in the air at some moment |
| Tool or hit | 5 to 8 | wind-up 120 to 250, strike 30 to 60, hold 80 to 120, back 80 to 120 | Slow, fast, stop. Sound, chips and shake on the hit frame |
| Pick up, plant | 5 to 7 | 80 to 120 | Bend the knees; the hand really reaches the thing |
| Four-legged walk | 8 (4 is too few) | by distance | See below |
| Trees, plants | 3 to 6, or a shader | 150 to 250 | Only what is on screen, each with its own start time |

## Faults
| Label | Cause and fix |
|---|---|
| **HEAD SNAPS** | The head jumps sideways or left-right-left. **Usual cause: frames are trimmed and then centred by their box.** A tail or arm that swings changes the box, so the body moves the other way. Give every frame of a clip the same canvas and one pivot (between the feet), never the middle of the box |
| **TURN FLICKER** | Side, back, side, back while walking diagonally. The game picks the view from tiny steps. Keep the old view until the new one is clearly stronger (about 1.4 times) **and** has lasted about 0.12 s |
| FEET SLIDE | Speed and stride differ. Advance the frame by distance / stride |
| STUCK MID-STEP | Standing uses a walk frame. Always go to a real standing frame, also sideways |
| SIZE PULSES | Frames redrawn or scaled one by one. Trace over the first frame |
| FOOT LINE MOVES | The lowest foot is not on the same row in every grounded frame |
| COLOURS FLICKER | Each frame got its own palette. Reduce all frames together |
| BOILING | Inner shading changes at random. Copy unchanged parts, move them as one piece |
| DEAD FRAME, LOOP SEAM | Last frame repeats the first, or is far from it. The last frame is one step **before** the first |
| ALL IN STEP | Everybody blinks, breathes, sways together. Random start time and slightly different speed |
| STIFF | One part moves, the rest is frozen. Hips, chest, head and arms follow each other, never on the same frame |
| ROTATED SPRITE | Turning a finished sprite in the engine gives mixed pixels. Draw the angles |

A pixel cannot move half a step. For smaller motion change the colours at the edge instead of the outline (sub-pixel animation), and do it for the whole clip or not at all.

## Four-legged animals
- **Walk order:** right hind, right front, left hind, left front, evenly spaced. Two or three feet are always down.
- Cats put the hind paw about where the front paw was. Shoulders and hips rise by turns; the **head stays nearly level and looks ahead** [own].
- Trot: diagonal pairs together. Gallop: back bends and stretches, all feet gathered once in the air. A walk played fast is not a run.
- Tail and ears move late and little. The tail base stays on the spine.
- Front and back views: the head never leaves the middle line of the body; only shoulders, hips and tail sway, 1 pixel for small animals.
- Size against a person: kitten below the knee, hen at the knee, goat and sheep at the hip, cow at the chest or shoulder.

## People
- Arms move against the legs, also seen from front and back. Elbows and knees stay bent a little.
- Knees and hands never poke through a skirt or coat; hems follow late.
- Tools: both hands on the handle, tool drawn as its own picture per frame, feet planted, weight goes back and then forward.

## In the game
- One table per clip: frames, pivot, stride or times, hit frame, whether it loops.
- Blend by finishing the step or going through a short stop pose; pixels cannot be cross-faded.
- Animate only what the camera sees.
- A cut-out rig drawn by code gives many frames cheaply: rotate parts from the original drawing each time, never from an already rotated one, then snap to the palette. Joints overlap by 2 to 3 pixels.

## Check
```
python S/pixel_check.py anim <folder of frames | gif | sheet.png --cols N> [--loop] [--hop] --out sheet.png
```
Trimmed frames of different sizes are placed bottom centre, as many games do, so the check shows what the player sees. `--hop` for clips that leave the ground.
Then look at the sheet enlarged, and at the clip in the game: walking in a circle, stopping in every direction, next to a wall.

## Sources
- Frame counts and run timing: https://slynyrd.com/blog/2018/8/19/pixelblog-8-intro-to-animation
- Walk order of four-legged animals: https://www.eurekalert.org/multimedia/616431 and https://gamedeveloper.com/art/animating-four-legged-beasts
- Sub-pixel motion: https://someanimatorwannabe.substack.com/p/animator-techniques-sub-pixel-animation and https://pixeljoint.com/forum/printer_friendly_posts.asp?TID=16389
- The four-legged and sub-pixel pages were read as search summaries only. Idle, tool and pick-up times are our own starting values.
