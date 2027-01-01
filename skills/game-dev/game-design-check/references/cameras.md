# Camera by kind of game

Starting points, to be tested in motion. Our camera rules win where they differ: `_reference/rules/CAMERA_BASICS.md`.

| Game | Start with | Test that can break it |
|---|---|---|
| Side view, threat ahead | Flat side camera, leads the travel direction, keeps some space behind | Sprint, stop at a wall, turn back. Both threats seen before they can hit? |
| Top-down with aiming | Small still zone in the middle, limited shift toward the aim | Strafe away from the aim at the map edge. Enemies hidden under the HUD? |
| Isometric tiles | Fixed angle, show the chosen floor, fade only what blocks the view | Stacked tiles, bridges. Does the picked tile match the outline? |
| Platformer | Hold the ground line on small hops, show the landing before take-off | Smallest and largest jump, moving lift, long fall |
| First person | Direct look, steady crosshair, view effects separate from the shot | Each axis alone, recoil while aiming, firing in a doorway |
| Third person, cover | Shoulder offset, camera sweeps for walls, aim point from camera to weapon | Narrow corner. Does the near wall stop a shot when the muzzle is covered? |
| Racing | Leads along the road, limited speed effect, calm horizon | Hill top, drift, hard brake, reverse. Is the braking sign seen in time? |
| Strategy | Free pan, zoom to the ground under the cursor, stop at map edges | Zoom over a slope, orders given through the UI |
| Puzzle | Linked clues in one frame, close-up you can leave at any time | Cancel halfway, narrowest screen |

- **View distance:** top speed × time the player needs, plus braking distance, must be visible ahead.
- **Smooth follow:** blend weight `1 - exp(-dt / time)`, so it is the same at every frame rate. Reset it on teleports, cuts and loads.
- **Landing marker:** a blob shows what is below now. A landing marker needs the real jump simulated, moving platforms included. Hide it when there is no valid landing.
- **Pixel art:** whole-number scale; snap the camera and sprites to the same grid only when drawing, never in physics.
- Shake, bob, roll and speed zoom get an off switch. The game still reads without them.
