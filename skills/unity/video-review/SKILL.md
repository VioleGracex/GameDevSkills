---
name: video-review
description: "Review a gameplay video the person sends: find faults, stutter and lag, then fix them."
---

# Video review (Unity)

Follow `D:/UnrealProjects/_reference/rules/VIDEO_REVIEW.md`: C stutter check, D review and fix. Scope words like "do not fix" win. Paths in it that start with `_reference/`, `_tools/`, `_shared/`, `_library/` or `.claude/` are inside `D:/UnrealProjects`. Skip its v1 gate, `stamp_kit.py`, `-autoplay` and submission parts: they are Unreal only.
- ffmpeg is not on PATH: `C:\Program Files\ShareX\ffmpeg.exe` or `imageio_ffmpeg`. The video tools read any game: `D:/UnrealProjects/_tools/film_scan.py`, `moment_frames.py`, `video_check/`.
- Load `human-anatomy` when 3D bodies are in frame, `human-anatomy-2d` for sprites and Spine, `world-logic` or `world-logic-2d` for the level.
- Enemies and NPCs are reviewed like the hero: strips of every move, glide, stop, loop and wall-clip checks, and their clip files opened.

**Where the cause usually is in Unity**
| Seen | Look at |
|---|---|
| Regular small jerks of the camera or hero | moved in `FixedUpdate` and followed in `Update`: Rigidbody Interpolate on, camera in `LateUpdate` |
| One long hitch at the first shot, effect or enemy | first use: warm up shaders (ShaderVariantCollection or GraphicsStateCollection), pool and spawn once behind the loading screen |
| A hitch every few seconds | garbage collection: Profiler, GC Alloc column; incremental GC on |
| Feet slide | clip speed and move speed differ: measure the clip, set the blend tree thresholds from it |
| A pose pops | transition without a duration, or "Has Exit Time" missing; blend 0.15 to 0.3 s |
| Tearing | VSync off (`CLAUDE.md`, frame rate) |
| Things pass through each other | `transform.position` instead of a Rigidbody or CharacterController move; Collision Detection: Continuous Dynamic for fast ones |

Measure stutter in a **development build** with the Profiler, not in the Editor.

## Full description (for search)
Load when the person sends a gameplay video of a Unity game (a .mp4/.mkv path, with or without screenshots, timestamps or pasted feedback) to find faults and fix them, or asks whether it stutters or lags. Not for compressing or editing a recording for upload (that is video-edit).
