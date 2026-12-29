# Installed Blender 5.3.1 Addons (Use Only When Helpful)

All addons below are installed and verified in `D:\steam\steamapps\common\Blender\blender.exe` (Blender 5.3.1).  
Clean Windows archives for syncing to another PC are stored in `F:\blender addons\`.

**Rule of thumb:** Prefer native `bpy` / modifiers (`CLOTH`, `SHRINKWRAP`, `SOLIDIFY`, `DATA_TRANSFER`, `WeightedNormal`, `bpy.ops.uv.unwrap`, `UCX_` naming) for simple transforms, weight smoothing, and modifiers. Use these addons **only** when their compiled solvers or UE5 pipelines beat raw `bpy`:

| Addon | Blender Module Name | Use Only When... |
| :--- | :--- | :--- |
| **Cloth Body Deformer** (`v1.23.10`) | `Cloth_Body_Deformer` | Extracting cloth from body faces, solving bidirectional cloth↔body push-out/compression, and baking to shape keys. |
| **Auto-Rig Pro** (`3.79.25`) + **Rig Tools** (`3.79.20`) + **Proxy Picker** (`1.1.11`) | `auto_rig_pro-master`, `rig_tools`, `proxy_picker` | Auto-rigging characters, retargeting to UE5 Mannequin skeletons, or exporting UE5-ready FBX with root motion. |
| **UVPackmaster 4** (`4.2.0-u1 PRO`) | `uvpackmaster4` | Tight, multi-threaded UV island packing for game meshes (run `uvpm-engine-pro-4.2.0-windows-x64.exe` to update the engine in `C:\Program Files\UVPackmaster\engine4`). |
| **Animation Layers** (`2.4.5`) | `Animation_Layers` | Non-destructive additive animation layers on top of CC0 clips (finger curls, grips, elbow/clavicle fixes, breathing) without editing base keyframes. |
| **SimpleBake** (`v2.9.15`) | `SimpleBake` | Batch high-to-low PBR map baking (Normal, AO, Curvature, Roughness, Metallic, Albedo) with cages and channel packing. |
| **QRemeshify** (`1.1.0`) | `QRemeshify` | Converting sculpted or SDF high-poly characters/clothes into clean, animation-ready quad topology. |
| **Smart Remesh** (`3.0.4`, Extension) | `bl_ext.user_default.smart_remesh` | Alternative automated quad/hard-surface remeshing when `QRemeshify` is not ideal for a mesh. |
| **Better FBX** (`6.3.5`) | `better_fbx` | Importing/exporting complex FBX rigs or shape keys when native Blender FBX or Auto-Rig Pro hits issues. |
| **SDF.R** (`17.0.6`) | `rust_gpu_sdf_addon` | Interactive GPU SDF prototyping in Blender (note: scripted SDF assets still follow `_reference/rules/SDF_CLAY_PIPELINE.md`). |
