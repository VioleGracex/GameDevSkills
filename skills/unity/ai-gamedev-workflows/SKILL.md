---
name: ai-gamedev-workflows
description: "AI game-making runbooks and scripts (Blender, Unity)."
---

# AI-Native GameDev Workflows & Technical Architecture

Use this skill when implementing automated generative game pipelines, building modular
environments, training local computer vision models on synthetic 3D data, extracting mocap
from video diffusion, or scripting physics-based destruction and procedural animation.

---

## 1. Division of Labor Architecture

The AI-native game pipeline enforces strict functional boundaries between four specialized nodes:

```
+---------------------------------------------------------------------------------------------------+
| 1. REASONING & ORCHESTRATION (Claude Opus / Frontier LLM)                                         |
|    - Engine game systems & gameplay loops (Godot 4.x / Unity / Unreal)                            |
|    - Standalone automation scripts (Blender Python API, batch manifests, data parsers)           |
|    - Automated QA test harnesses & fault-injection suites                                         |
|    - Procedural animation algorithms & inverse kinematics                                         |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 2. VISUAL CONCEPTS & SURFACE DETAIL (Multimodal LMM - GPT / Gemini)                               |
|    - Architectural blockout paint-overs & mood exploration                                        |
|    - 1-meter square orthographic material concept images                                          |
|    - Grime, water stain, and surface rust decals                                                  |
|    - Emissive signage, kanji glyphs, and brand artwork                                            |
|    - Viewport screenshot aesthetic critique & color grading feedback                              |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 3. FEED-FORWARD GENERATIVE MESH & VIDEO (Tripo 3D / Video Diffusion)                             |
|    - Headless batch 3D mesh synthesis for complex standalone props (Tripo CLI)                     |
|    - Multi-angle motion synthesis from composite reference frames (Seedance / Omni)               |
|    - Volumetric fluid / explosion video clips for flipbook particle sprites                       |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 4. DETERMINISTIC GEOMETRY & LOCAL VISION (Python / PyTorch / Physics Engine)                      |
|    - Millimetric snap grid enforcement & watertight module assembly                               |
|    - Local computer vision joint tracking (fine-tuned Meta DINOv2)                                |
|    - Deterministic 3D ray intersection for spatial reconstruction                                 |
|    - Rigid body dynamics & fracture impulse solvers (Jolt Physics)                                |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Procedural Facades & Scripted Computer Vision (`build_facade.py`)

### 2.1 The Hybrid Architectural Rule
- Pure Image-to-3D (Tripo): Fails modularity. Edge vertices do not snap to grids, topology is non-manifold, and props protrude off the wall plane (e.g. AC units sticking out nearly 1 meter).
- Pure Code (Blender Python): Clean topology, but sterile, clinical procedural noise lacking organic weathering.
- **The Hybrid Rule (WINNER)**: Blender Python builds the rigid structural framing (pilasters, recesses, guide rails) snapped to grid coordinates; surface materials and organic grunge derive from AI-generated concept art.

### 2.2 Scripted Image Measurement & Extrusion
In Blender's embedded Python environment, read 2D concept images to automate parametric modeling:
1. Load concept image ($W \times H$).
2. Scan vertical and horizontal pixel brightness gradients to locate structural openings (shop entrance plinth $x_0, x_1, z_0, z_1$, window sill offsets, pilaster widths $pw$).
3. Construct watertight geometry snapped to metric grid units:
   ```python
   # Blender Python API Facade Generation
   import bpy

   def box(x0, x1, y0, y1, z0, z1, mat_name):
       mesh = bpy.data.meshes.new("Box")
       obj = bpy.data.objects.new("Box", mesh)
       bpy.context.collection.objects.link(obj)
       # Construct 8 vertices and 6 quad faces
       verts = [
           (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
           (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
       ]
       faces = [
           (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4),
           (2, 3, 7, 6), (0, 3, 7, 4), (1, 2, 6, 5)
       ]
       mesh.from_pydata(verts, [], faces)
       mesh.update()
       return obj

   # Example: concrete pilaster from measured width
   box(0.0, pw, -0.04, 0.30, 0.0, cz0, "Concrete")
   ```

---

## 3. Procedural Seamless Textures & Grime Decals

### 3.1 Half-Width Offset Cyclic Seam Blending
AI-generated 1-meter texture patches have distinct boundary edges. Erase them with a half-width offset blending algorithm:
1. **Spatial Shift ($W/2, H/2$)**: Shift the image cyclically:
   $$I_{\text{offset}}(x, y) = I_{\text{raw}}\left(\left(x + \frac{W}{2}\right) \pmod W, \left(y + \frac{H}{2}\right) \pmod H\right)$$
   This relocates mismatched boundary edges into the exact center of the image, forming clean orthogonal axes.
2. **Cross-Bilateral Feathering**: Apply a feathered alpha gradient mask along the horizontal and vertical center lines, cross-dissolving the seams. The resulting texture repeats indefinitely without visual lines.
3. **PBR Normal & Roughness Extraction**:
   - Tangent Normal Map: Convolve using horizontal and vertical Sobel filters ($S_x, S_y$):
     $$N_x = -\frac{\partial I}{\partial x}, \quad N_y = -\frac{\partial I}{\partial y}, \quad N_z = \frac{1}{\text{strength}}$$
   - Roughness Map: Invert luminance, adjusting gamma so porous concrete exhibits high micro-roughness while glazed tiles reflect sharp specular highlights.

### 3.2 Grime & Grunge Projection Decals
To eliminate tiling repetition across multi-story buildings:
1. Differential Analysis: Compare the weathered facade image against a clean baseline material.
2. Luminance Keying: Pixels falling below a calibrated brightness threshold ($Y < Y_{\text{clean}} - \Delta$) are keyed as dirt, rust streaks, and moisture stains.
3. Decal Layering: Project the grime mask onto the 3D model via secondary UV coordinates, floating $0.5\text{ mm}$ over the base geometry to break visual uniformity across entire street blocks.

---

## 4. Headless Tripo CLI Batch Pipeline

### 4.1 Declarative Manifest (`rooftop-camp.yaml`)
Automate generation of dozens of standalone 3D props in parallel without manual web UI interaction:
```yaml
batch_version: "2.0"
output_dir: "./assets/props/rooftop/"
concurrency_limit: 6
defaults:
  texture_resolution: 2048
  target_polycount: 3000
  pbr_maps: true
tasks:
  - id: "gas_bottle"
    views:
      front: "./concepts/gas_bottle_front.png"
      side: "./concepts/gas_bottle_side.png"
      back: "./concepts/gas_bottle_back.png"
    scale_bounds: [0.35, 0.35, 0.95]
  - id: "generator"
    views:
      front: "./concepts/generator_front.png"
      side: "./concepts/generator_side.png"
    scale_bounds: [0.80, 0.60, 0.70]
```

### 4.2 Automated Post-Processing Script
1. **Concurrency & Fault Tolerance**: Execute via `tripo batch --config rooftop-camp.yaml` with a concurrency limit of 6. Cache asset hashes locally to ensure failed jobs resume idempotently without double-charging API credits.
2. **Quadric Decimation**: If generated meshes exceed the polygon budget (e.g. 5,000 faces returned vs. 3,000 budget), apply automated quadric edge-collapse decimation in headless Blender.
3. **180° Yaw Rectification**: Models occasionally generate facing backwards. Render 4-direction orthographic projections ($0^\circ, 90^\circ, 180^\circ, 270^\circ$), calculate feature alignment against the concept front view, and rotate the model around the vertical axis.
4. **Collision & Metric Scaling**: Calculate bounding boxes (AABB), scale geometry to metric dimensions, and bake convex collision hulls for the physics engine.

---

## 5. Non-Humanoid Video-to-Mocap Pipeline ('video2rig')

Human motion capture tools (Mixamo, Kimodo) fail on fantasy creatures (dragons, trolls, centaurs, giant rats) due to lack of training datasets. The `video2rig` pipeline solves this:

```
+---------------------------------------------------------------------------------------------------+
| 1. DUAL-CAMERA COMPOSITE PROMPTING                                                                |
|    - Render unrigged 3D model in neutral pose from two orthographic cameras:                      |
|        * Left Half: Front View (0 deg azimuth)                                                    |
|        * Right Half: Side View (90 deg azimuth)                                                   |
|    - Stitch side-by-side into a single 16:9 composite frame                                       |
|    - Feed into Video Diffusion (Seedance / Omni) as Image-to-Video                                |
|    - Diffusion advances both panels in lockstep within the same latent space                      |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 2. ZERO-SHOT SKELETON RIGGING (UniRig + Heuristic Cleanup)                                        |
|    - UniRig predicts skeletal bone hierarchies directly from raw mesh                             |
|    - Automated Heuristic Cleanup:                                                                 |
|        * Ground Contact: Verify unbroken bone chains for all limbs touching ground               |
|        * Sagittal Symmetry: Enforce bilateral mirror symmetry across X=0                          |
|        * Skin Enclosure: Raycast bone segments against mesh; clamp protruding bones inside       |
|        * Finger Pruning: Collapse dense finger bones into simplified palm clusters                |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 3. LOCAL DINOv2 FINE-TUNING ON SYNTHETIC GROUND TRUTH                                             |
|    - In Blender, author script rendering 3,000 synthetic poses across Front + Side views          |
|    - Randomize joint limits within biomechanical bounds; inject velocity blur on fast limbs       |
|    - Perturb lighting/color to simulate video diffusion artifacts                                |
|    - Log pixel-perfect 2D coordinates for Left (Orange), Right (Blue), and Middle (White) joints  |
|    - Fine-tune Meta DINOv2 backbone on the 3,000 pairs in ~30 minutes on a single local GPU       |
|    - Evaluates video frames in milliseconds with zero limb-crossing identity swaps                |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 4. DETERMINISTIC 3D RAY INTERSECTION                                                              |
|    - Front Camera provides: (X_front, Z_front)                                                    |
|    - Side Camera provides: (Y_side, Z_side)                                                       |
|    - 3D Position resolved mathematically:                                                         |
|        X = X_front,  Y = Y_side,  Z = (Z_front + Z_side) / 2                                      |
|    - Disparity |Z_front - Z_side| serves as error metric; clamp violations via IK limits           |
+---------------------------------------------------------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
| 5. THE SYNTHETIC GROUND TRUTH EXAM                                                                |
|    - Author complex randomized ground-truth animation in Blender                                  |
|    - Render through dual-camera rig and process with fine-tuned DINOv2 tracker                    |
|    - If tracking error > 1.5 cm or any limb swaps identity, tool fails exam and is barred         |
+---------------------------------------------------------------------------------------------------+
```

---

## 6. Jolt Physics & Dynamic Destruction

### 6.1 Voronoi Cell Glass Fracturing
1. Impact Detection: Projectile raycast intercepts glass pane collider, registering impact point $\mathbf{P}_{\text{impact}}$ and velocity vector $\mathbf{v}_{\text{bullet}}$.
2. Procedural Shattering:
   - Compute localized 2D Voronoi cell decomposition centered at $\mathbf{P}_{\text{impact}}$ with dense radial clusters tapering into larger outer shards.
   - Instantiates dynamic rigid bodies for each shard.
   - Applies an impulse vector directed along the bullet's trajectory:
     $$\mathbf{I}_{\text{shard}} = m_{\text{shard}} \cdot v_{\text{bullet}} \cdot \mathbf{d} + \mathbf{v}_{\text{random\_spread}}$$
3. Performance Optimization: Glass shards despawn or freeze to static colliders after $3.0\text{ seconds}$ of inactivity.

### 6.2 Cascading Domino Shelf Physics
- Bottle and can rigid bodies possess calibrated center-of-gravity offsets, physical mass ($0.3\text{ to }0.5\text{ kg}$), and static/dynamic friction coefficients.
- Impact from a bullet or projectile causes localized toppling; falling cylinders transfer kinetic momentum to neighboring assets, initiating natural chain-reaction collapses across entire shelving tiers.

### 6.3 Procedural Hand/Arm Interaction IK
- Doors avoid sliding open automatically upon proximity triggers.
- A physical hand and forearm rig utilizes two-bone inverse kinematics (Two-Bone IK) to reach, grasp the door handle, and push/pull the door panel, anchoring player immersion.

---

## 7. Procedural Hexapod Locomotion (Alternating Tripod Gait IK)

### 7.1 Tripod Grouping & Phase Inversion
Alien arachnids and insectoids utilize an alternating tripod gait authored entirely in code:
- **Tripod A**: Front-Left (L1), Middle-Right (R2), Back-Left (L3).
- **Tripod B**: Front-Right (R1), Middle-Left (L2), Back-Right (R3).
- While Tripod A is in stance phase (clamped to ground), Tripod B is in swing phase (moving forward).

### 7.2 Ground Pinning & Anti-Slide Mathematics
1. Stance Phase: Downward raycasts from the hip joint locate the terrain or staircase collider. The foot world coordinate $\mathbf{P}_{\text{world}}$ is pinned; as the creature moves forward, the foot moves backward relative to the body coordinate space. Foot sliding is mathematically eliminated.
2. Swing Phase: When the body advances past the stance anchor by half a stride length ($d > \text{stride} / 2$), the foot lifts off along a parabolic Bezier arc toward the target forward anchor.
3. Velocity Adaptation: Stride distance and cycle frequency scale dynamically with body velocity ($v$), ensuring fast bugs take wider, faster strides naturally without animation blend trees.

---

## 8. Automated Quality Assurance & Fault Injection

### 8.1 11-Case Modularity Corruption Suite
Before deploying procedural modular levels, run automated fault injection:
- Test 11 corruption permutations: vertical height steps, staggered horizontal offsets, 180° flipped modules, missing bridge conduits, and abrupt 90° corners.
- Verify that procedural utility algorithms automatically instantiate elbows, flexible conduits, and junction boxes with zero disconnected gaps.

### 8.2 Headless Navmesh Traversal Bot
- Spawn a headless agent at ground level to sequentially pathfind across every stairwell, gallery catwalk, and bridge up to rooftop goals.
- Log agent velocity and position. Automatically halt the build and output exact coordinate coordinates if the agent stalls, enters an infinite loop, or drops below collider bounds.

---

## 9. Headless Blender Python Runbook & The 11-Point Mesh Census

When authoring Blender Python scripts for headless generation, automated pipelines, or CI/CD:

### 9.1 Headless CLI Execution Rules
- **Force Traceback Exits**: Always supply `--python-exit-code 1` so that Python errors crash the process rather than reporting exit code 0:
  ```bash
  blender --background --factory-startup \
          --python-exit-code 1 \
          --python build.py -- --out ./dist --mm 20
  ```
- **CLI Argument Order**: Place `-o <path>` strictly after the `.blend` file argument; loading the blend file overwrites earlier output paths. Pass script arguments after `--`.

### 9.2 Headless API Rules (No `bpy.ops`)
- **Zero `bpy.ops` in Headless Mode**: `bpy.ops.mesh.*` and `bpy.ops.object.*` poll for interactive viewport contexts and fail headlessly with `RuntimeError: context is incorrect`. Directly manipulate geometry via `bpy.data` and `bmesh`.
- **Applying Modifiers Headlessly**:
  ```python
  # DO NOT USE: bpy.ops.object.modifier_apply(modifier="Boolean")
  dg = bpy.context.evaluated_depsgraph_get()
  mesh = obj.evaluated_get(dg).to_mesh()
  ```
- **Boolean Solvers**: Always specify `solver='EXACT'`. The default `FLOAT` solver fails on overlapping geometry, and `MANIFOLD` fails on non-manifold inputs.
- **Scale Definition**: `unit_settings.scale_length` is display-only. Explicitly define `MM = 0.001` at module level (1 Blender unit = 1 meter) and parameterize all dimensions in module-level constants.

### 9.3 The 11-Point Mesh Census Assert
Render images cannot reveal flipped normals, internal voids, or non-manifold edges. Scripts must terminate with automated programmatic assertions:

```python
import bmesh
from mathutils.bvhtree import BVHTree

bm = bmesh.new()
bm.from_mesh(obj.data)

nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
flipped     = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
loose       = sum(1 for v in bm.verts if not v.link_faces)
degenerate  = sum(1 for f in bm.faces if f.calc_area() <= 1e-4)

tree = BVHTree.FromBMesh(bm, epsilon=1e-5)
selfhit = len(tree.overlap(tree))

assert (nonmanifold, flipped, loose, degenerate, selfhit) == (0, 0, 0, 0, 0), "Mesh Census Failed"
assert abs(obj.dimensions.x - EXPECTED_WIDTH) < 1e-5, "Dimensions mismatch"
```

### 9.4 The 4-Step Prompt & Refinement Loop
1. **System**: Pin Blender LTS (e.g., 5.2 LTS, Python 3.13), ban `bpy.ops`, mandate `MM = 0.001`, `EXACT` booleans, and parameter tables.
2. **Generate**: Output parameter block as a table first, followed by script ending in census asserts.
3. **Critique**: Render an offscreen 6-orthographic-view contact sheet via `gpu.init()` with EEVEE or Workbench. A vision model evaluates visual proportions and aesthetics against the parameter spec.
4. **Patch**: Instruct the model to alter *only* numerical values in the parameter block via a git diff, preserving geometric logic.

---

## 10. Procedural Creature Architecture: FRAME → FLESH → WARP

To eliminate the failure mode where AI-generated 3D meshes tear or collapse upon rigging, decouple anatomical structure from visual design:

```
+-------------------------------------------------------------------------+
| 1. FRAME (Parametric Armature)                                          |
|    - Joint chains, limb counts, and IK constraints set before any mesh  |
|    - Posture & weight distribution calibrated for locomotion physics    |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
| 2. FLESH (Volumetric Muscle Growth)                                     |
|    - Procedural hulls/metaballs grown along bone vectors                |
|    - Guarantees natural skin weight binding without mesh tearing        |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
| 3. WARP (Parametric Deformation)                                        |
|    - Strangeness/alien traits applied as offset vectors                 |
|    - Invert spine curves, collapse joints, or taper limb proportions    |
+-------------------------------------------------------------------------+
```

- **Skeleton-First (FRAME)**: Define joint positions, limb lengths, rotational limits, and center-of-mass before any mesh is generated. Weight distribution determines creature posture (e.g., predatory forward lean vs. lumbering defensive bulk).
- **Volumetric Flesh (FLESH)**: Procedural muscle hulls (metaballs, skin modifiers, or parametric capsules) grow along bone vectors. The resulting mesh strictly respects joint pivots and skin weights.
- **Stylization as Deformation (WARP)**: Alien or monstrous traits are applied last through parametric vector offsets.
- **Mass Variation**: Because the skeleton and deformation stages are controlled by top-level parameter constants, generating 100 functional variants requires only numerical mutations, preserving full rig stability at negligible token cost.

## Full description (for search)
Architectural runbooks, scripts, and algorithms for AI-native game development. Covers Blender Python computer vision facade extrusion, headless Blender Python automation with the 11-point mesh census, FRAME-FLESH-WARP procedural rigged creature architecture, video-to-mocap (video2rig) dual-camera prompting with local DINOv2 synthetic training, procedural seamless texturing (half-width offset blending), luminance thresholding grunge decals, headless Tripo CLI batch manifests, Jolt Physics destruction (Voronoi glass fracturing & domino cascades), and procedural hexapod locomotion (alternating tripod gait IK).
