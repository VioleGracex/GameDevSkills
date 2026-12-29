---
name: evidence-shots
description: "Proof screenshots: which frame, camera spot and lens show a fault. Load before any check picture or saying \"fixed\"."
---

# Evidence shots: proof a strict reviewer can't argue with

A screenshot is evidence only if the fault **would be visible in it if the fault were there**.
A wide play-camera shot of a knee near a plinth proves nothing. A grazing shot along the plinth face at knee height does.
Before every shot, ask: *if the shin were 2 cm inside the plinth, would this picture show it?* If not, move the camera.

## 1. When to shoot (and when not)
| Shoot | Don't |
|---|---|
| After each fix of clipping, anatomy, grip, prop, cloth or camera: 1 focused set per fix | Suites of every angle of every clip "to be safe" (lean QA rule) |
| At the critical moment of every pick-up, hand-over, landing, sit, arrest, strike contact | Autoplay runs as a check (only when the person asks) |
| Before writing "fixed", "clean" or "no clipping" in a report | Desktop/screen grabs (never: capture inside the game, `-RenderOffscreen`) |
| When a measurement says OK but the move looks suspicious | Films (only when the person asks) |
| When a review/person names a moment: shoot that exact moment first, from their side | Shots of a stand-in mesh, a T-pose or a different clip than the one in game |

Final proof is always **in game** (the real mesh, LOD, materials, clip blend and code offsets). Blender shots are for fast iteration before import and for colour/x-ray sheets (`human-anatomy` colour sheets).

## 2. Find the frame before the angle
1. **Measure, then shoot.** Run the clip and log the per-frame distance that matters (foot bottom to floor, shin to plinth face, hand to grip, prop to torso). The evidence frame is the **worst frame** (deepest or closest), plus the frames 2 before and 2 after.
2. **The contact moment needs a strip too:** 12 consecutive frames at 30 fps around it (CLAUDE.md, critical moments).
3. Never shoot "some frame of the clip". A clip that clips for 4 frames looks clean in 90% of random frames.

## 3. Freeze the frame in game (UE 5.8 C++)
Use a test switch, never the editor: `-<Prefix>Shot=<moment>` (pattern: `SodiumSwell/Source/SodiumSwell/Private/SSWMoveTest.cpp`, `-SSWHitShot`; ScarletPierHunt `SPHMoveTest.cpp`).
```cpp
// 1) Put the hero at the moment: play the real clip/montage, then hold it at the worst time T.
Mesh->GetAnimInstance()->Montage_SetPosition(Montage, T);   // or SingleNode: Mesh->SetPosition(T, false)
UGameplayStatics::SetGlobalTimeDilation(W, 0.0001f);        // freeze world, rendering keeps going (not SetGamePaused: some ticks stop updating bones)
// 2) Evidence camera: its own ACameraActor, aimed at a BONE, never at the actor origin.
Cam = W->SpawnActor<ACameraActor>(); Cam->GetCameraComponent()->SetConstraintAspectRatio(false);
Cam->GetCameraComponent()->SetFieldOfView(30.f);            // long lens, see section 5
const FVector Target = Mesh->GetSocketLocation(TEXT("calf_r"));   // the part under test
const FVector L = Target + Dir * Dist;                       // Dir/Dist from the angle table
Cam->SetActorLocationAndRotation(L, (Target - L).Rotation());
PC->SetViewTarget(Cam);                                      // hard cut, it's a test view (no QA camera-snap)
// 3) Wait for TSR, shadows and streaming to settle: >= 8 frames on the frozen pose, then:
FScreenshotRequest::RequestScreenshot(Dir_ / FString::Printf(TEXT("%s_%s_%s.png"), *Moment, *Part, *View), false, false);
```
- Run: `UnrealEditor-Cmd <Game>.uproject -game -RenderOffscreen -ResX=1920 -ResY=1080 -<Prefix>Shot=<moment>` through `heavy_lock.py`.
- Settle first: warm-up ~90 frames after load (shaders, sky capture), `r.ForceLOD 0` and skeletal `ForcedLodModel 1` so you judge LOD0, motion blur off.
- **Never hide the thing being tested** (the plinth, the floor, the other body). Hide only what blocks the line of sight and isn't part of the question (`SetActorHiddenInGame` on that one prop), and say so in the shot name (`_occluderhidden`).
- If the evidence camera lands inside a wall, move along the same plane (raise or shorten), don't hide the wall.

## 4. Angle table: where the camera goes for each fault
General law: **look along the contact surface** (grazing, the surface is seen edge-on as a line) so any crossing shows as a part *past the line*; add one view **perpendicular** to it so the gap size reads.

| Fault to prove absent | Must be in frame | Camera (height, direction) | Extra view |
|---|---|---|---|
| Foot sinks / floats | sole, ankle, floor around both feet | **at ankle height (pitch 0, ±3°)**, side-on to the foot, 80–150 cm | front at ankle height; never from above: that hides sinking |
| Foot slides while planted | both feet, floor texture or a mark | **fixed** camera (does not follow), top-down or side; 3 frames over the contact window | the measured slide number in the name |
| Shin/knee/foot into a prop (plinth, step, crate) | the prop's face edge and the whole lower leg | **on the prop's face plane**, at knee height, looking along the face | perpendicular, side-on at the same height |
| Knees crossing / legs through each other | both legs hip to foot | front at hip height | top-down |
| Hand on grip / prop through palm or fingers | hand, whole grip, wrist | 25–40 cm, **five sides**: palm, back, thumb side, little-finger side, below | full-size 1:1 crop |
| Arm or elbow into torso | upper arm, flank, chest | front and back at chest height | straight above |
| Shoulder dislocated / squashed (arms up) | both shoulders, neck, upper arms | **from behind at shoulder height** and 30° above | front |
| Elbow or knee bending the wrong way | the whole limb | **perpendicular to the bend plane** (side of the limb) | none |
| Wrist broken / twisted ("candy wrapper") | forearm, wrist, hand | along the forearm's axis from the hand side, and side-on | twist_check number in the name |
| Head/neck angle | head, neck, chest | side profile at head height | 3/4 front |
| Held prop vs body (≥ 1 cm clear) | the prop and the nearest body part | in the plane through both, at their height | top-down |
| Weapon through head or legs | weapon, head or legs | side-on and top-down at the worst frame | play camera |
| Cloth/armour poke-through | the garment at the joint in its most bent pose | 4 sides at joint height, then 30 cm close-ups of elbows, knees, armpits, hips | none |
| Two bodies (hand-over, arrest, grapple) | both bodies, both contact points | **perpendicular to the line between them**, at contact height | over-the-shoulder of each |
| Camera inside a wall / view blocked | the play view only | the **real play camera** at that spot | none (free cam proves nothing here) |
| Floating prop / gap at base | the prop base and its support | at base height, grazing the support surface | 4 sides |

## 5. Lens, distance and framing
- **Long lens:** FOV 25–40°, camera 60–200 cm away. Wide lenses (90° play FOV) bend lines and hide centimetre gaps. Play-camera shots are a separate, extra proof of what the viewer sees.
- **Fill the frame with the question:** the part under test covers at least 1/3 of the frame height. A body part that's 80 px tall proves nothing.
- **Light:** the contact is lit and not inside the hero's own shadow. If it is, move the camera to the lit side; don't add lights to the scene.
- 1920×1080 capture. Judge at **full size** (crop, never thumbnails). Review copies: 720p or crop, JPG ~85.
- Keep the same camera for **before and after** (same bone, same direction, same distance), or the comparison is meaningless.

## 6. Blender shots (before import)
- Orthographic cameras on the same table's directions, aimed at the bone's world head/tail, `ortho_scale` to fit the part + 20%.
- Frame = the worst frame from the measurement (`scene.frame_set(f)`), include the floor plane and the prop meshes.
- Workbench, flat or x-ray for clipping; `human-anatomy` colour sheets for colour per limb with measured faults and red-pen notes.
- Run through `heavy_lock.py`. Blender proof is never the final proof: the in-game shot is.

## 7. Naming, files, report
- `Review/<moment>_<part>_<view>_<before|after>.jpg`, e.g. `lotone_shin_r_plinthplane_after.jpg`; numbers measured in the name if any (`_gap8cm`).
- Before/after pairs side by side in one image when reporting a fix.
- Report one line per shot set: moment, views, measured number, verdict. "Checked side and front" must name what was in frame.
- Delete raw frames after the review (keep only the chosen JPGs).

## 8. Shots that prove nothing (reject your own)
- Play camera only, wide, hero small in frame.
- Feet from above or 45° down (sinking hidden).
- A follow camera for foot slide (the camera moves with the foot).
- Random frame of the clip instead of the worst frame.
- The prop under test hidden, out of frame, or the contact behind the other leg.
- Contact in deep shadow, motion-blurred, TSR ghosting (shot taken < 8 frames after the freeze), or a LOD1+ mesh.
- Blender only, for a fault the person saw in game.
- Before and after from different cameras.

## Full description (for search)
Load before taking any screenshot meant as proof, in the running game (free camera) or in Blender. Typical cases: checking feet, legs, hands or any body part for clipping in an animation, a grip, a prop contact, a hand-over, cloth or a camera spot, or before writing "fixed". Says when to shoot, how to freeze the exact frame, where to put the camera for each kind of fault (grazing angle along the contact surface, ankle-height for feet, five sides for hands), lens and distance, what must be in frame, naming and size, and which shots prove nothing.
