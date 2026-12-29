---
name: fp-hand-posing
description: "Hands and grips (FP Hand Studio): pose first-person hands or any character holding an item, then check contact and clipping."
---

# First-person hands and grips (Unity)

**Read first:** `D:/UnrealProjects/.claude/skills/fp-hand-posing/SKILL.md`, in full: pose order, checks, motion rules and the person's hard rule (hands only through FP Hand Studio). Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.

## What changes for Unity
- **Config:** `<Project>/Tools/fp_rig_config.json` with `export_dir` outside `Assets/`; copy the finished FBX in. Heavy runs use `--game <Project>`.
- **Export:** `bake_export_ue5` writes a normal FBX in cm. After the first import measure the arms: an upper arm is about 0.28 m. If it is 28 or 0.0028, fix "Convert Units" or the export scale once, never with a scaled parent object.
- **Import:** Rig Generic (hands and helper bones stay exact; Humanoid moves fingers and drops prop bones). Export at 30 or 60 fps; Anim. Compression Optimal with rotation error 0.1 or less. No scale curves.
- **Prop in the hand:** an empty child of the hand bone as the socket, set from the studio's prop transform; pivot at the grip. Never move the item each frame from a script in `Update` (one frame late): parent it, or use `LateUpdate` or a Multi-Parent Constraint.
- **Two hands on one item:** Animation Rigging, Two Bone IK for the support hand onto a grip point on the item; weight eased over 0.1 to 0.15 s. IK corrects at most 5 cm.
- **Arms on their own layer,** drawn by a URP Render Objects feature (depth and field of view override), so they never cut into walls on screen. An overlay camera also works, but URP's TAA is off as soon as cameras are stacked. Shadows and muzzle flashes still show the truth: also pull the weapon back before a wall.
- **Pull back before a wall:** each frame sweep the item's own box or capsule from the shoulder to the muzzle (`Physics.CapsuleCast`, layer mask without the player). Back at once, forward again slowly (0.2 s or more after it is free), so quick key taps never push it into the wall. Test: tap W and D fast at a wall and on a ramp.

## Check
The studio's contact check and six-side sheet for every held pose, then the same moment in the Game view at the real field of view (`evidence-shots`).

## Full description (for search)
Load before posing or animating first-person hands, or any held-item grip of any 3D character, for a Unity project. Grips are made and checked in Blender with FP Hand Studio (contact, clipping, joint limits), then exported to Unity. Covers the studio rules and the Unity side - arms camera, sockets, Animation Rigging, clip import.
