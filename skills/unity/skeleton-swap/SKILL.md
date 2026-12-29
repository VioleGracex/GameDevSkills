---
name: skeleton-swap
description: "Rig a new human or retarget clips: choose the skeleton once. Also for twisted arms or broken wrists after a retarget."
---

# Skeleton choice and retargeting (Unity)

**Take the first that fits:**
1. **Same skeleton as the clips:** Rig = Generic for both, same Avatar. Nothing is retargeted, nothing breaks.
2. **Humanoid:** both the character and the clips are Rig = Humanoid. Good for walks, talks and whole-body moves. It drops extra bones (twist, prop, tail) and moves hands by up to a few cm.
3. **Skeleton swap in Blender:** when hands must hit exact places, or Humanoid keeps twisting arms. Read `D:/UnrealProjects/_reference/SKELETON_SWAP.md` in full and follow it; it is the only copy of the rules, still in test. Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.

## Humanoid set-up that prevents the usual faults
- **Configure Avatar:** every bone green, then **Enforce T-Pose** and look: arms level, palms down, thumbs forward, feet flat. A model that rests in an A-pose with a wrong T-pose here gives twisted arms in every clip.
- **Muscles & Settings:** play each slider to its ends. Set the arm, forearm and leg twist shares (about 0.5) and keep Translation DoF off unless the clips need it.
- **Clip import:** Root Transform Rotation, Position Y and XZ: bake into pose for moves in place; "Based Upon: Feet" for Y, so nobody floats or sinks. Loop Match green on loops.
- **Foot IK** on for walk and idle states. Hands on objects: Animation Rigging on top, at most 5 cm.
- **Mirror** in the clip import only for moves that hold nothing.

## Body type
A clip must suit the body: never a woman's clip on a man's body or the reverse, and proportions close to the clip's own. Search with the body in the words: `python D:/UnrealProjects/_tools/clip_catalog/clip_search.py "male walk"`. Fix by choosing another clip set, never by bending joints.

## Check
Range of motion first, then every clip with the `human-anatomy` colour sheets, then 12 frames in the Game view. Joint limits: `D:/UnrealProjects/_reference/JOINT_LIMITS.md`.

## Full description (for search)
Load before rigging a new 3D human for Unity, choosing its skeleton, retargeting clips (Mesh2Motion, Quaternius, Mixamo, Humanoid), or when retargeted clips keep coming out wrong (twisted arms, bad lean, broken wrists, floating feet). Explains when Unity's Humanoid retargeting is enough, how to set up the Avatar, and when to put the character on the clip pack's skeleton once in Blender instead.
