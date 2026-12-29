---
name: evidence-shots
description: "Proof screenshots: which frame, camera spot and lens show a fault. Load before any check picture or saying \"fixed\"."
---

# Evidence shots (Unity)

**Read first:** `D:/UnrealProjects/.claude/skills/evidence-shots/SKILL.md`. Everything applies except section 3, which is Unreal code; use the one below. Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.

## 3. Freeze the frame in Unity
```csharp
// test code only (Editor or a PlayMode test), never in the game
animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
animator.Play("Attack", 0, worstTime / clip.length);      // the real state in the real controller
animator.Update(0f);                                      // pose is now set
animator.speed = 0f;                                      // hold it; Time.timeScale = 0 also stops particles and physics
yield return null;                                        // LateUpdate, IK and constraints run
var target = animator.GetBoneTransform(HumanBodyBones.RightLowerLeg).position;   // aim at a bone, never the root
cam.fieldOfView = 30f; cam.nearClipPlane = 0.02f;
cam.transform.position = target + dir * dist;             // dir and dist from the angle table
cam.transform.LookAt(target);
for (int i = 0; i < 8; i++) yield return null;            // TAA and shadows settle
```
- **Capture:** `cam.targetTexture` = a 1920x1080 RenderTexture, `cam.Render()`, `ReadPixels`, `EncodeToPNG`. This works in `-batchmode` as long as `-nographics` is **not** passed. `ScreenCapture` needs a visible Game view.
- **UI is not in a camera render:** Screen Space Overlay canvases and UI Toolkit panels need their own target (Canvas on Screen Space Camera, or PanelSettings.targetTexture), then join the two pictures. Working example: `D:/UnityProjects/LostFromLight/Tools/` (`run_unity.sh`, `join_shots.py`).
- **Editor open:** use the Unity connection's Game view screenshot with the Editor paused at the frame.
- Clip length and blending: pose the **blend** you suspect (set both weights), not only the clean clip.
- Quality level = the one players get; LOD 0 forced (`LODGroup.ForceLOD(0)`) for body checks; motion blur off.
- Delete old pictures before a run, so an old frame never passes for a new one. Save to `<Project>/Logs/shots/`, the chosen JPGs to `<Project>/Review/`.

## Full description (for search)
Load before taking any screenshot meant as proof in a 3D Unity game or in Blender - feet, hands, grips, prop contact, clipping, cloth, floating props, camera spots - and before writing "fixed". Says when to shoot, how to freeze the exact frame in Unity, where the camera goes for each kind of fault, lens and distance, and which shots prove nothing.
