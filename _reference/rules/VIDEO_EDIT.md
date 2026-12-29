# Editing the person's recording for submission (every game; person's rule, 16 Dec)

> Submit page, 3:00 limit and win-and-lose-on-tape: only for the games in `_reference/parsewave/games.txt`.

This is only about preparing a finished recording for upload. It never reviews or fixes the game: for that, see `VIDEO_REVIEW.md`.

The person writes, for example, "under 250 mb", "make it smaller", "name it <Game> V6", "speed 1.25", "cut to 2:20", "remove the small freezes", "black screen between win and loss", or "what improved since last video".

**ffmpeg** is not on PATH. Use `C:\Program Files\ShareX\ffmpeg.exe`, or `python -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())"`.

## 1. Edit the recording for upload
- **Output:** `D:\Videos\<Game>_V<N>.mp4`, with the next free N. Never overwrite the original.
- **Size and format:** 1080p, keep the source fps, H.264, AAC sound, under 250 MB. Work out the bitrate from the length: `(240 MB × 8) / seconds − 0.16 Mbps` for the audio. Use two-pass or `-preset slow`.
- **Pure gameplay:** no transitions, titles or effects unless asked.
  - Speed up (`setpts` + `atempo`) only when asked.
  - Cut only where asked. "Only after win window" means end right after the win screen.
  - "Black screen between win and loss" means a 1 s black gap with silence.
- **"Remove small freezes":** find runs of 3+ duplicate frames (`mpdecimate`) and cut them out, keeping the sound in sync.
- **Length:** a take over 3:00 breaks `WIN_AND_LOSE_ON_TAPE.md`. State the length and the limit in one line, as a fact. **Never shorten the video unless the person asks, and never suggest it** (person's rule, 23 Dec): no offer to trim, cut, speed up or re-record, no closing question about it.
- **"Check for stutter then make 250 mb":** count duplicate-frame runs first (`mpdecimate`, see `VIDEO_REVIEW.md` C). Report them with their times. Encode only if none would be visible to a reviewer; otherwise say so and stop.
- Update `Docs/coordination/submit.html` with the new file.

## 2. What improved since the last video
- Find the previous video's file time.
- List the commits and closed cards since then, grouped as the viewer sees them: look, characters, animation, UI, gameplay, sound.
- 3 to 6 short lines in plain words, ready to paste. No file names or code.
