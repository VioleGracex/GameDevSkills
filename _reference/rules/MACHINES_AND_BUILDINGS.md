# Machines, robots, buildings and stairs (person's rule, 30 Dec)

Two rules carry everything here:
1. **Machines: metal does not bend.** Every hard part is rigid, turns about a real pin, and still touches its neighbour in every pose.
2. **Buildings: parts cross or bury, they never share a face.** At each join one part runs on and the other stops against it.

Picture guide: `_share/BuildGuide/Machines_and_Buildings_Guide.pdf`. Numbers marked * are our own starting values, not a standard: change them for the scale and write why.

## 1. Robots and machines

### Joints
- **One rigid part, one bone, weight 1.0.** No blended weights on metal, plastic or wood. Only hoses, belts, rubber boots and cloth bend.
- **The bone sits on the axis of the pin,** at the centre of the round part, with one bone axis along the pin. A pivot off the centre makes the part swing out of its socket. Measure it: under 1 mm off at real scale.
- **Show what joins them.** Each joint is one of these, modelled so that the player sees it:

| Joint | Looks like | Moves | Use for |
|---|---|---|---|
| Hinge | fork with a tongue between, pin through both | 1 axis | elbow, knee, jaw, hatch, finger |
| Turntable | round plate on a round plate | 1 axis | waist, turret, wrist roll, neck |
| Ball | ball in a cup that covers more than half of it | 3 axes, limited | hip, shoulder, mirror, small robots |
| Two hinges in a row | cross-shaped block | 2 axes | shoulder, ankle, gun mount |
| Slider | rod in a sleeve, block on a rail | 1 direction | piston, drawer, lift, press |

- **Round ends share the pin's centre.** The tongue's end and the fork's ends are arcs round the pin, so the joint looks closed at every angle. A square end opens a gap on one side and cuts into the neighbour on the other.
- **Overlap inside, clearance at the sides.** The tongue goes past the pin by at least its own half width. Between tongue and fork leave 0.5 to 1% of the part's size*, at least 2 cm on large machines seen from far away (closer faces flicker).
- **A turned part never leaves its base.** Ball: the cup still covers more than half at full swing. Turntable: both plates have the same axis and the upper one sits in a lip.
- **Stops are real.** Each joint has a minimum and maximum angle, and where it stops something visible stops it (a lug, the housing, armour). Armour plates are placed after the range is known.

### Pistons, rods and cables
- **A piston is two parts.** The sleeve is pinned to one side, the rod to the other. Each aims at the other's pin. Solve them after the joint has moved, and never let the piston drive the bone that drives it.
- **The rod never leaves the sleeve.** Longest pin-to-pin length = closed length + stroke, with at least 20% of the rod still inside*. A single rod can therefore reach at most about 1.8 times its closed length. If the joint needs more, move the pins closer to the hinge or use a telescopic rod.
- **The rod keeps its length.** It slides; it is never scaled. Scaling squashes its end.
- **Hoses and cables** have a fitting at both ends, and each fitting belongs to the part it is screwed into. Length at least 1.1 times the largest distance between the ends*, bend no tighter than 5 times the hose's thickness*. Bones or a spline in between, never a stretched tube.

### Things that turn together
- **Wheels:** angle in degrees = distance / radius x 57.3. Taken from real ground speed, never a fixed spin.
- **Gears:** same tooth size, centres exactly radius + radius apart, opposite directions, speed ratio = teeth of the driver / teeth of the driven. Start the second one half a tooth round so teeth sit in gaps.
- **Tracks and chains:** a whole number of links on one closed path. Links on the ground stand still in the world while the machine drives over them. Path speed = sprocket radius x turning speed (radians).
- **Belts:** both pulleys have the same rim speed.
- **Every moving part has a driver.** Follow the chain from motor or muscle to the last part. A part that turns with nothing driving it is a mistake; so is a motor that drives nothing.

### Motion
- **Order each frame:** body, joints from the body outwards, feet on the ground, then pistons, then cables, then steam and sound.
- **Motors ramp:** start and stop in 0.1 to 0.3 s, steady in between. The heavier the part, the slower and later it moves. It settles once, with a small shake, never like rubber.
- **Joints with a load move one after another** or with an offset, not all in the same frame.
- **A floating part needs a visible reason** (magnet ring, thruster, magic glow) and keeps the same distance.
- **Breaking:** parts come off at a joint, with the pin or a torn end showing. They drop as loose items (`_shared/LooseItems`).

### Checks
- Bend every joint to minimum, middle and maximum, then the worst pairs (hip with knee, shoulder with elbow), and look from four sides.
- `machine_check.py` in the `machines-and-buildings` skill does it by numbers: a part that no longer touches its parent is `GAP`, two parts that are not neighbours but cross are `CLASH`, a rod out of its sleeve is `ROD-OUT`. All three must be 0.
- In the game: 12 frames at 30 fps of each movement from the play camera and close to each joint.

## 2. One mesh or separate parts

| Make it one mesh | Keep it separate |
|---|---|
| A flight of stairs: steps, sides and underside | Railing, when the same piece repeats |
| The wall shell of one storey, with its openings cut | Door leaf, shutters, windows that open or break |
| A door or window frame | Glass (own material; may stay in the frame's mesh if it never breaks) |
| A roof with its edge boards | Chimney, sign, gutter, lamp: things you swap or repeat |
| Plinth and steps in front of a door | Anything the player can move, open, break or pick up |

- **The question to ask:** would a builder pour or build it in one go, and does it stay still? Then it is one mesh.
- **One mesh means joined, not only grouped.** Unite the parts and delete the faces inside, so no two surfaces lie in the same place.
- **Not the whole street.** One mesh per storey, room or building of up to about 20 m*, so hidden parts can be skipped and the light looks right.
- **Repeated pieces** are one mesh used many times (instances), in a saved `BP_` Blueprint.

## 3. Who runs on, who stops

| Join | Runs on (longer) | Stops against it (shorter) |
|---|---|---|
| Wall corner | The wall the player sees most, the front, over the full width | Side walls, between front and back wall |
| Wall and floor | The floor slab, under the wall | The wall stands on the slab, 5 cm down into it |
| Slab edge outside | Either the wall covers it, or a band stands 3 cm or more out | Never level with the wall's outer face |
| Wall and roof | The roof, 30 to 60 cm past the wall | The wall, ending inside the roof's thickness |
| Wall and ground | The wall or plinth, 30 cm or more into the ground | The ground, never level with the wall's bottom edge |
| Plinth and wall | The plinth, 3 cm or more further out | The wall |
| Window or door in a wall | Beam above and sill below, 10 to 20 cm past the opening on both sides | Side posts, between beam and sill |
| Loose frame (counter, crate, fence) | The posts, full height | The rails, between the posts |
| Inside wall and outside wall | The outside wall | The inside wall, 5 cm into it, never through it |
| Skirting, trims | Out from the wall by 2 cm or more | Ends turned or stopped at the door frame |
| Beams that cross | The lower beam carries, the upper one rests on it | Never two beams in the same height |

- **"5 cm into it" is safe.** Two parts that cross at an angle don't flicker. Only faces that lie in the same plane, less than 2 cm apart and facing the same way, do.
- **Walls have thickness:** outside 20 to 30 cm, inside 10 to 15 cm. Never a single sheet: light leaks and the edge at a door shows.
- **Kit pieces** stay inside their grid box and touch its edge only where the next piece joins. Corners and pillars are their own pieces and stand 3 cm proud of the walls, which covers the seam.
- **Same grid, same pivot** for the whole kit: pivot on the grid corner, lengths in whole grid steps.

## 4. Stairs
- **One flight is one mesh.** Steps, risers, sides and underside are one closed body.
- **Step height 16 to 18 cm, step depth 28 to 30 cm.** All steps in a flight are the same. Number of steps = storey height / 17.5, rounded, then divide the height by that number.
- **The sides (stringers) are the long part.** They run from under the lower floor to inside the upper floor. The steps sit between them, 1 to 2 cm into each side.
- **Bottom:** the flight goes 5 cm into the lower floor, so no step lies level with the floor.
- **Top: the upper floor is the last step.** The flight's highest step lies one step height lower, and its back goes 5 cm into the edge of the slab. A top step level with the floor flickers.
- **Against a wall:** 5 cm into the wall, or 3 cm or more away with a visible side. Never exactly on it.
- **Step edges** stand 2 to 3 cm over the riser below.
- **Width:** 120 cm or more; 180 cm or more with a third-person camera*. Headroom 220 cm or more above the step edges, more if the camera needs it.
- **Landing** after about 16 steps and at each turn, as deep as the stair is wide.
- **Railing** 90 to 100 cm above the step edges, posts on a step and never hanging beside it, ends fixed to a post or a wall.
- **Collision: one smooth ramp** along the step edges for walking, plus the visible steps for the foot placement. Slope under 40 degrees (Unreal's walk limit is about 45). Character `MaxStepHeight` stays at its default of 45 cm.
- **Both ends lead somewhere** a character can stand (`world-logic`).

## 5. Checks before a building goes into the game
- `python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- "D:/steam/steamapps/common/Blender/blender.exe" -b --factory-startup -P D:/UnrealProjects/_tools/zfight/zfight_check.py -- <file> --height-cm <height>` shows no finding (`FLUSH-PARTS` included).
- Look at each corner, sill, eave, step end and slab edge from close by, at a flat angle, while the camera moves.
- Walk up and down each stair in the game: no jumps, feet on the steps, camera free.
