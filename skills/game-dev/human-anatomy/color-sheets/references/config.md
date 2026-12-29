# Job file reference (`run.py --config job.json`)

```jsonc
{
  "blend": "C:/path/scene.blend",          // optional: open this first (rigs, meshes, actions)
  "out": "C:/path/out_sheets",             // ASCII-only path
  "fps": 30, "tile_px": 640,               // tile size in px (480 for quick looks)
  "forward_axis": [0, -1, 0],              // the hero's forward in its object space (Blender default -Y)
  "floor_z": 0.0,                          // optional: enables the foot-below-floor check
  "characters": [                          // first = hero (coloured); the rest grey
    {"name": "hero", "file": "C:/path/hero.fbx",            // optional: import (.fbx .glb .gltf .blend)
     "armature": "Armature",                                 // optional: object name; else first new armature
     "clip_files": ["C:/path/walk.fbx"],                      // optional: animation-only imports
     "location": [0, 0.6, 0], "rotation_deg": [0, 0, 0],     // optional placement
     "head_meshes": ["hair", "scalp", "brow"],               // name parts coloured as head
     "exclude_meshes": ["cape"],                              // name parts hidden from render and checks
     "bone_overrides": {"Bip01_L_Weapon": ["L", "hand"]}},   // fix the rig map
    {"name": "partner", "role": "other"}
  ],
  "props": ["ring", "cup"],              // mesh name parts drawn gold and used by "held"
  "prop_files": [],                        // optional prop imports
  "prop_standins": [                       // a prop that exists only as a bone
    {"name": "ring", "bone": "partner:ring", "shape": "torus", "size": [0.08, 0.011], "offset": [0,0,0], "rotation_deg": [0,0,0]}],
  "limits": {                              // defaults shown; a project may set stricter
    "contact_gap_cm": 1.0, "penetration_cm": 1.0, "wrist_bend_deg": 70, "elbow_bend_deg": 155,
    "knee_bend_deg": 160, "spacing_cm": 0, "floor_cm": 2.0, "sample_every": 3, "max_depth_m": 0.15, "occlusion_m": 0.04},
  "colors": {"hand_L": [1, 0.5, 0.5]},     // override any palette key
  "view_dirs": {"low_front": [1, 0, -0.3]},// extra views: [forward, left, up] in the hero's frame
  "phases": [
    {"name": "2_hold",
     "actions": {"hero": "Handover", "partner": "Receive"},   // exact name, or a unique part of it
     "frames": ["start", 8, 15, "end"],
     "held": [{"prop": "ring", "by": "hands", "frames": [8, 15]}],   // by: hands | hand_L | hand_R
     "areas": [
       {"name": "hands", "focus": ["hero:@hand_L", "hero:@hand_R"], "scale": 0.7,
        "views": ["behind", "right", "left", "above"], "xray": ["above"]},
       {"name": "legs", "focus": ["hero:@spine", "partner:@spine"], "offset": [0, 0, -0.5], "scale": 1.3,
        "views": ["left", "right", "behind", "above"]},
       {"name": "body", "focus": ["hero:@spine"], "scale": 2.3, "views": ["left", "behind_3q"], "xray": ["left", "behind_3q"],
        "measure": true}]}
  ]
}
```
Focus points: `Name:bone_name`, or `Name:@segment_side` (centre of all bones of that segment, e.g. `@hand_R`, `@foot_L`, `@spine`, `@head`).
Views: `front behind left right front_3q front_3q_r behind_3q behind_3q_r above below` (relative to the hero), plus `view_dirs`.
Segments: `upper fore hand clav thigh shin foot` with `_L`/`_R`, and `spine head tail wing`.

## Manual marks (`<sheet>.manual.json`)
```json
{"marks": [
  {"text": "ELBOW FLARED OUT\nhairpin bend", "tile": [0, 1], "at": [320, 140], "r": 50},
  {"text": "RING FLOATING\nno finger contact", "key": "ring-gap", "tile": [1, 0], "at": [300, 330]}
]}
```
`tile` = [column, row] (columns = views in order, x-ray copy right after its solid view; rows = frames), `at` = pixel in the
tile, `r` = circle radius. Same `key` (or same text) = same number on every tile.

## Finding kinds (`findings.json`, auto marks)
| kind | meaning |
|---|---|
| `limb_in_body` | hero limb point inside another character (ray test, depth to nearest surface) |
| `self_clip` | any part (arm, leg, hand, foot, head, clavicle) inside a non-neighbouring part of the same body: arm in chest, crossed knees, hand in head; upper arm/thigh/clavicle vs torso use a 3 cm fold limit |
| `prop_in_body` | any prop point inside a character (prop through chest, case through thigh) |
| `prop_gap` | a held prop is further than `contact_gap_cm` from the holding hand |
| `elbow_bend`, `wrist_bend`, `knee_bend` | angle between the two segments past the limit |
| `too_close` | pelvis-to-pelvis distance under `spacing_cm` |
| `foot_below_floor` | a foot point under `floor_z` by more than `floor_cm` |
Auto marks show only in tiles where the point is visible (or in x-ray tiles).
