---
name: game-clothes
description: "Clothes, boots, armour, uniforms, hats, wigs for rigged characters: what is one mesh, a separate part, a normal map or nodes. Load before making or fixing any."
---

# Game clothes (Unity)

**Read first:** `D:/UnrealProjects/.claude/skills/game-clothes/SKILL.md`, in full. The whole Blender method, its scripts (`D:/UnrealProjects/.claude/skills/game-clothes/scripts/`) and its list of failures apply as written. Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.
Its ban on Mixamo is for contract games only: here the licence decides (`CLAUDE.md`, Assets).

## Instead of its step 10 (export and import)
- **Export:** FBX, no leaf bones, apply scale FBX_SCALE_ALL, tangent space on, one skinned mesh per garment group on the **same armature** as the body.
- **Model import:** Rig = Humanoid (or Generic for creatures) with "Copy From Other Avatar" for clothes exported on their own; **Skin Weights 4 bones**, or Custom up to 8 when shoulders need it (Quality settings > Skin Weights must allow it too); BlendShapes on for correctives; Normals = Import; Read/Write off.
- **Correctives:** drive the `CR_*` blend shapes from the bone angle with `SkinnedMeshRenderer.SetBlendShapeWeight` in `LateUpdate` (0 to 100, not 0 to 1).
- **Clothes as their own renderer:** give it the body's `bones` array and `rootBone` in the same order, or it stays in the bind pose. Same bounds as the body, or it vanishes at the edge of the screen.
- **Hide covered skin:** delete it in Blender, or split it into its own submesh or renderer and turn that off.
- **Materials (URP Lit):** normal maps are Y+ (OpenGL), so no green flip from Blender. Smoothness = 1 - roughness, stored in the alpha of the metallic map: wool 0.12 to 0.14, brass 0.75 to 0.84. Lit has no sheen: use Complex Lit or a small Shader Graph with a soft rim for wool and velvet.
- **Capes and long coat tails:** the baked cloth method (`_reference/CAPE_CLOTH_PIPELINE.md`) exports as normal bone animation. Turn off keyframe reduction for those clips (Anim. Compression = Off or Optimal with small errors). Unity's Cloth component only for a small loose piece with sphere and capsule colliders.
- **Files:** models in `Assets/<Game>/Art/Characters/`, sources outside `Assets/`, one line each in `Docs/ASSETS.md`.

## Check
Posed checks in Blender as the skill says, then the same poses in the Game view from the play camera: front, side, back, three-quarter (`evidence-shots`). Review them yourself (no subagents).

## Full description (for search)
Load before making, remaking or fixing clothes, costumes, uniforms, armour, hats, capes or wigs on any rigged 3D character for a Unity project (Blender to Unity). The proven method - garments made from the body's own surface so they keep its weights, modelled pieces where anatomy shows, smoothed weights, rigid props on one bone, shoulder correctives, cloth maps, posed checks - plus the Unity export and import settings. For 2D characters use human-anatomy-2d.
