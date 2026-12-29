# 9-Slice Border Mathematics & Engine Standards

How 9-slice borders work across Unity and Unreal Engine, and how they are calculated.

---

## 1. The 9-Slice Grid Division

A 9-slice image divides a single sprite into 9 logical zones:

```text
+----------+-----------------------+----------+
|  Top-    |      Top Edge         |  Top-    |
|  Left    |      (Stretches X)    |  Right   |
+----------+-----------------------+----------+
|  Left    |                       |  Right   |
|  Edge    |        Center         |  Edge    |
| (Stret-  |     (Stretches        | (Stret-  |
|  ches Y) |       X and Y)        |  ches Y) |
+----------+-----------------------+----------+
| Bottom-  |     Bottom Edge       | Bottom-  |
|  Left    |     (Stretches X)     |  Right   |
+----------+-----------------------+----------+
```

- **Corners (4 zones)**: Never scale or distort. They preserve the exact radius, bevel, and stroke.
- **Edges (4 zones)**: Scale along a single axis (Top/Bottom stretch horizontally, Left/Right stretch vertically).
- **Center (1 zone)**: Scales in both directions to fill the remaining area.

---

## 2. Unity vs Unreal Coordinate Conventions

### Unity Engine
Unity stores 9-slice borders in pixels measured inward from the four edges:
```yaml
spriteBorder: {x: Left, y: Bottom, z: Right, w: Top}
```
*Note the order*: **Left ($x$), Bottom ($y$), Right ($z$), Top ($w$)**.
- In C#: `Vector4 border = new Vector4(left, bottom, right, top);`
- In uGUI: Requires `Image.type = Image.Type.Sliced`.
- In UI Toolkit: `unity-slice-left`, `unity-slice-bottom`, `unity-slice-right`, `unity-slice-top`.

### Unreal Engine
Unreal Engine stores margins as normalized fractions or pixel values:
```text
Margin = FMargin(Left, Top, Right, Bottom)
```
*Note the order*: **Left, Top, Right, Bottom**.
- In Slate/UMG: Set `Draw As` to `Box` or `Border`, and set the `Margin` struct.

---

## 3. Safe Border Calculation Formula

For a shape with corner radius $r$ and stroke width $s$:
$$\text{Safe Border} = r + s + 2 \text{ px}$$

*Example*:
A panel with a 20px corner radius and a 4px outline stroke requires:
$$\text{Border} = 20 + 4 + 2 = 26 \text{ px}$$
This ensures all curves and antialiasing pixels remain safely inside the non-stretching corner quadrant.
