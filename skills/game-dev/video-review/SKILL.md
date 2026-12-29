---
name: video-review
description: "Review a gameplay video the person sends: find faults, stutter and lag, then fix them."
---
Follow `_reference/rules/VIDEO_REVIEW.md` (D:/UnrealProjects): C stutter check, D review and fix. Scope words like "do not fix" win.
ffmpeg is not on PATH: `C:\Program Files\ShareX\ffmpeg.exe` or `imageio_ffmpeg`. Tools: `_tools/film_scan.py`, `_tools/moment_frames.py`.
Load `human-anatomy` when bodies are in frame, and for games in `_reference/parsewave/games.txt` read `_reference/parsewave/FEEDBACK_ROUNDS.md` for moderator notes.
Enemies and NPCs are reviewed like the hero: strips of every move, glide/stop/loop/wall-clip checks, their clip files opened, colour sheets for each enemy clip (VIDEO_REVIEW.md D3.4).

## Full description (for search)
Load when the person sends a gameplay video (a .mp4/.mkv path, with or without screenshots, timestamps or pasted feedback) to find faults and fix them, or asks whether it stutters or lags, for any game in this folder. Not for compressing or editing a recording for upload (that is video-edit).
