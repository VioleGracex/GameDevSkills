# Character sculpt technique: SDF body + shell fur (PipsPineconePicnic, 2026-11-22)

Read this before modelling any furry or soft character by script. For clothes, accessories and multi-part characters, read `_reference/rules/SDF_CLAY_PIPELINE.md` too: only the skin is one field, and every other part is its own mesh. Code: `PipsPineconePicnic/Tools/blender/`
(`pip_design.py`, `pip4_sdf.py`, `build_pip_v4.py`, `pip3_paint.py`, `pip3_rig.py`).

## Why
Pip went through 3 rounds of "loft + blobs + voxel union + crease fillet" and was still rejected: the head looked
flat, the cheeks looked like separate balls, the tail was a rigid sausage and the fur read as a painted texture.
Voxel-unioning separate meshes only welds them. It never blends their forms. Harsh match went from 50% to about 65% in
one round once the technique changed.

## 1. Reference first
- A flat 2D sheet misleads (it under-read Pip's head by 20%). Remake it with `/mf-bei` as a stylised 3D-render
  turnaround (front, 3/4, side, back, plain background) and measure that remake.
- Put every measured number in one pure-Python design module (`pip_design.py`). The sculpt, painter, satchel and
  rig all read from it, so nothing drifts.
- Measure from the remake with one scale: ground row and ear-tip row give px per model unit. Then read the eyes,
  nose, mouth, cheek width, head top and chin, belly, elbows and paws from the same scale.

## 2. Body = one signed-distance field (system Python: numpy, scipy, scikit-image)
- Grid at 1.25 concept px (about 29M voxels, 110 MB float32). Each primitive is evaluated only inside its bounding
  block, so the whole sculpt takes about 20 s.
- Ellipsoids `k0*(k0-1)/k1`, capsules with a tapering radius, and spheres, combined with polynomial smooth-min.
  The blend radius k does the sculpting:
  - head + broad lower-face mass + cheeks: k 20 to 26. This is what makes the cheeks part of the head.
  - muzzle k 14, chin k 9, upper arm k 12
  - forearm k 4 (a soft crease where it rests on the belly), fingers and toes k 2.5 to 4, ear tufts k 1.5 to 3
- Carve with smooth subtraction: eye sockets (a sphere at the eyeball centre, r×1.03, k 4) and flat soles (the
  half-space below the ground, k 2).
- Do not carve a mouth groove at grid scale: it comes out jagged. Paint the mouth.
- Ears: a leaf in the ear's own frame (side / forward / axis), with width tapering `(1-h)^0.6`, a front dish carved
  with k 2, and 5 thin flame tufts from the tip. Label the ear voxels so the painter knows them (pid 1).
- Tail: the union of spheres along a dense Catmull-Rom path (a 12-nearest kd-tree query, done in chunks of 600k
  points or it runs out of memory). Combed locks: ridges `cos(8θ + 9t + 1.3 sin 17t)^2.2` around the tube, with
  parallel-transport frames, stronger toward the tip. Blend only the root into the body (k 12, t < 0.12). Keep the
  curl in one frontal plane behind the body: a curl that comes forward makes a hollow ring in side view.
- Low-frequency noise (coarse grid / 10, cubic zoom): tail 1.4 px, body 0.55, ears 0.2, face front × 0.2.
  More than that reads as a lumpy sponge.
- Marching cubes, then in Blender: decimate to about 84k tris, beautify, smooth 3 times, shrinkwrap back to the
  high mesh, and copy labels across with a kd-tree.

## 3. Shell fur (the same method in Blender look-dev and in UE)
- 16 shells copy the skin mesh. Each vertex is offset by `n·L·w·h + flow·L·w·0.55·h^1.6`, so the hair lies combed:
  - flow runs down the body, away from the nose on the head, and toward the tip along the tail
  - w: tail 1.0, body 0.34, face front 0.19, ears 0.13; lids and nose are removed from the shells (they render
    black under alpha shells otherwise)
  - L = 18 px
- Strand mask `T_<Hero>_FurStrands.png`: 1024², 0.62 × random + 0.38 × 6-px clumps, sampled with Closest at about
  1.3 mm per cell. A shell at height h keeps strands where `mask > 0.04 + 0.92h`, so the tips thin out.
- Shell tint: D map × (0.78 + 0.30h), sheen 0.25. More contrast reads as terry towel.
- Things that sit on fur (straps, bags) are offset by more than the local fur length (6.5 px), or the shells
  swallow them.

## 4. Paint and rig
- The painter's masks (face cream edge, belly oval, ear inner with an orange rim, brows, mouth) must be re-measured
  whenever the proportions change. Old thresholds silently paint in the wrong places.
- The nose sits on the muzzle, so its AO bake is all body. Force AO to 1 for the nose.
- The whole jaw and cheek mass is weighted rigidly to the head (to below the chin, about 366 px here). Otherwise the
  neck stretches the cheeks into a "beard" when the head pitches.
- Bone positions come from the design numbers. After any geometry change, check the run frames for stretching.

## 5. Judging
- Compare at the same angles as the reference (front, 3/4, side, back) plus a face close-up. Score each feature
  harshly (head, body, tail, fur, ears, satchel). Silhouette overlap is never proof.
- Fix order: proportions and shape, then the face, then silhouette and anatomy, then colour and material, then
  detail.
