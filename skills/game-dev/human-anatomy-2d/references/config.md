# Marks & Manual Annotation Reference (`annotate_2d.py`)

## Auto marks (`<sheet>.marks.json`)
Generated automatically by `annotate_2d.py grid`:
```json
{
  "title": "giant_zombie.gif  [species: humanoid_full | style: monstrous_zombie]",
  "species": "humanoid_full",
  "style": "monstrous_zombie",
  "tile_w": 512,
  "tile_h": 512,
  "cols": 4,
  "rows": 2,
  "frame_count": 8,
  "marks": [
    {
      "kind": "edge_clip",
      "key": "edge_clip|top",
      "frame": 3,
      "tile": [2, 0],
      "box": [1280, 0, 1460, 48],
      "text": "EDGE CLIP (top)\nsprite touches margin"
    }
  ]
}
```

### Auto finding kinds
| `kind` | Meaning |
|---|---|
| `edge_clip` | Non-transparent (or foreground) pixels enter the safety margin along top / bottom / left / right edge of a frame. |
| `empty_frame` | Frame has zero visible foreground pixels. |
| `ground_drift` | Lowest visible pixel of a grounded frame is far above or below `--ground-y` (threshold `--ground-tol`, default `0.06` of tile height). |
| `loop_snap` | With `--loop`, the last frame differs sharply from frame 0 at the seam (mean pixel alpha/RGB delta above `--loop-threshold`). |

Drop false positives (for example, `ground_drift` on a jump apex frame) with:
```powershell
python annotate_2d.py draw --sheet out.png --marks out.marks.json --manual out.manual.json --drop-kind ground_drift --output out_issues.png
```

## Manual marks (`<sheet>.manual.json`)
Write these after inspecting every suspicious tile at full size with `annotate_2d.py tile`:
```json
{
  "marks": [
    {
      "text": "LIMB COUNT DRIFT\nonly 7 legs visible",
      "key": "spider-leg-count",
      "tile": [1, 1],
      "at": [260, 340],
      "r": 55
    },
    {
      "text": "BAKED VFX\nhit spark inside clip",
      "tile": [2, 0],
      "at": [390, 210],
      "r": 48
    }
  ]
}
```
- `tile`: `[col, row]` (0-indexed from top-left).
- `at`: `[x, y]` pixel coordinate inside that tile (or use `box: [x0, y0, x1, y1]` in absolute sheet pixels).
- `r`: circle radius in pixels (defaults to ~9% of tile size).
- `key`: optional grouping key — marks sharing a `key` (or identical `text`) share the same fault number across every tile where they appear.
- `n`: optional fixed fault number.
