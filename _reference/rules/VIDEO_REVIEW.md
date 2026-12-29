# Reviewing the person's gameplay video for fixes (every game; person's rule, 16 Dec)

A video arrives as a path (`D:\Videos\...`, `G:\...`, `.mp4` or `.mkv`), often with screenshots, timestamps, a pasted moderator note, or a few fast words. Read the words first. This file is for finding and fixing faults. Compressing, renaming, cutting or speeding up a recording for upload, and "what improved since last video", are a separate job: `VIDEO_EDIT.md` (skill `video-edit`).

**ffmpeg** is not on PATH. Use `C:\Program Files\ShareX\ffmpeg.exe`, or `python -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())"`. `_tools/film_scan.py` and `_tools/moment_frames.py` find it themselves.

## Which job?
| The person writes | Job | Section |
|---|---|---|
| "is it laggy?", "what fps?", "why do games lag while I record?" | Stutter check | C |
| A list of faults with times, "find all issues and fix", "here video of bug", "check last 5 seconds", "YOU DID NOT FIX ..." | Review and fix | D |
| "changes requested on your video for <Game>" (moderator) | Review and fix, plus `FEEDBACK_ROUNDS.md` | D |

**Scope words win.** "do not fix, just write in kanban" means table and cards only. "dont start fixes yet" means table only. "only visual bugs" limits the categories. "make X first so I can record" means do X, build READY, and say so.

## C. Stutter check
- Count duplicate-frame runs: `ffmpeg -i <video> -vf mpdecimate,showinfo -f null -`. A run of 3+ repeated frames at 60 fps is visible stutter. List each with its time.
- Separate game hitches from machine load:
  - Look at `heavy_lock.py --status` and what was running at the video's file time, such as lane builds, autoplay or Blender.
  - Recording while agents build makes stutter. The fix is the recording hold (`RECORD_PAUSE_ALL.bat`), not code.
- Game hitches: tie them to the play log (loads, shader compiles, GC, spawns). Fix them by `PRELOAD.md` and the hitch check.
- Answer the question first ("yes, 4 freezes at 0:24, 1:33, 3:06, 4:30"), then the cause.

## D. Review and fix
Order: request → re-check last round → analyse → table → cards → fixes in the same turn. Never stop to ask "should I fix these?".

### D1. The request
- Save the path, words, screenshots and timestamps to `<Game>/_prompts/`. Copy screenshots to `<Game>/Review/video_<YYMMDD>/given/`.
- Every clause is a numbered row, asides included ("flowers bend weirdly", "the slider colour is so bad"). None is dropped.
- Go to the person's timestamps first. A screenshot marks a kind of fault: find every other place it happens.
- "so bad", "audit harshly", or a bare "here video of bug" with no words means a full audit of every category.
- A pasted moderator or AI review is a list of leads. Check each claim on a frame before acting on it.
- **Design requests are built word for word.** Quote the person's words in the row ("W/S only, after mounting with E"). Never reinterpret a control scheme.

### D2. Re-check last round first
- Open the last `Review/video_*/issues.md` and that round's cards.
- Check every row marked Fixed at the same place, side and action in the new video.
- Anything still broken tops the table as **Still not fixed**, with why the last fix missed it:
  - checked from another side;
  - checked off-screen only;
  - not in the person's build;
  - only one case fixed.
- A fault reported twice changes method. It never gets a third patch the same way. Add a `QA-VIOLATION`, a gate item, or an `ANATOMY_MISTAKES.md` row so it can't come back silently.

### D3. Analyse: machines first, then eyes at full size
1. **Play log:** take `<Game>/Saved/Logs/` at the video's file time. Line it up with one clear event (level start, first hit). It explains freezes, `QA-VIOLATION`s and state changes.
2. **Scans:**
   - flicker and black frames: `python _tools/film_scan.py <video> --out <Game>/Review/video_<YYMMDD>/scan`;
   - whole video at once, no tokens: `python _tools/video_check/scan.py <video>` (flicker, freezes, lag, camera cuts, flashes, darkness, blur, sound, with timestamps). To look at the marks through filters: `python _tools/video_check/serve.py`. It also follows the bodies (gliding, one-frame pose jumps, two bodies in one spot, camera rushing at a body) and makes the pictures itself: `<out>/report/` holds one small annotated crop per mark (click = big picture), grids of the whole video and bodies, `report.html`; freezes and stutters are one line on top, never pictures (person's rule, 25 Dec). Shimmer of stairs, railings and grilles is measured (`shimmer.py`). It cannot see props running through each other (a railing into a column): look for those yourself and write them in `<out>/eye.json`, then scan again. Its body marks are weak and it does not measure joints: read `grid_body_*.jpg` for anatomy, and judge clipping, floating, grips and animation by eye;
   - stutter: section C;
   - sound: `ebur128` per event against the music bed. A one-shot more than 10 LU over the music is "too loud". The music must keep playing everywhere the player stood;
   - delays: count frames from cause to the first visible reaction. Over 6 frames (0.1 s) is felt. Over 12 is Critical.
3. **Overview sheets:** one frame per 0.5 s (1 s past 5 min), 4×3 sheets of 480-px frames labelled with time. Mark every odd moment and every critical one (pick-up, hit, death, landing, spawn, camera near a wall, menus, end screen).
4. **Close look:** 12 consecutive full-size frames at each mark, cropped to the question. `_tools/moment_frames.py` pulls them.
   - **Every character in frame, corpses too:** head, neck, shoulders, elbows, wrists and fingers, spine, hips, knees, feet on the ground, held items, clothes, hair. Check against `ANATOMY_MISTAKES.md` and `JOINT_LIMITS.md`.
   - **Enemies and NPCs get the same check as the hero (person's rule, 21 Dec: "you missed most critical part! animations of ENEMY"):** for every enemy in frame, its own 12-frame strip at each spawn, move, turn, stop, attack and exit. Look for: gliding (body moves while limbs hold still or slide on the floor), a pose that freezes or snaps when it stops or starts, clipping into walls, ledges and floors (climb-outs and drops too), the clip's loop point (a held or T-pose frame), and whether it reads as the threat it is meant to be. Also open the enemy's clip files: real length vs what the code assumes, held or rest frames. Then run `human-anatomy` colour sheets on every enemy clip (for a creature on a human rig, bake the clip onto the mesh in world space first so the root rotation survives). An enemy row is never Low.
   - **Every contact:** hand and grip, foot and floor, body and wall, prop and prop, cloth and body.
   - **Motion:** snaps between two frames, sliding or gliding, a held last frame, spawn from nowhere, a camera spin or jump.
5. **Contract:** read `Docs/idea.json` line by line against the video (camera type, controls, style, palette, win, loss, length). A miss is Critical.
6. **What the video can't show:** areas off-screen, sections not played, controller feel. One line.

### D4. The table: in chat, and in `<Game>/Review/video_<YYMMDD>/issues.md`
| # | Time | What a viewer sees | Severity | Likely cause | Fix | How it's checked |
|---|---|---|---|---|---|---|

- **Critical:** anything an eye or ear catches at normal speed or on a paused frame, however brief. That includes still-not-fixed and contract misses. When in doubt, it is Critical.
- **High:** felt more than seen (weak impact, unclear goal, 0.1 to 0.2 s delay, uncomfortable controls, a run over 3:00).
- **Low:** one line under the table, not carded.
- Groups, empty ones left out:
  1. Still not fixed
  2. Your requests
  3. Story & contract
  4. Characters & anatomy
  5. Animation
  6. Clipping
  7. Flicker & rendering
  8. Camera
  9. UI & cursor
  10. VFX
  11. World & look
  12. Gameplay & feel
  13. Sound
  14. Stutter
- Mark the person's own items "(you said)" or "(your shot)". "Likely cause" names a cause, not the symptom again. Rows that share a cause share one fix.

### D5. Cards, then fix and prove
- One card per cause, with the prompt's P-id and every row number it covers. Order:
  1. still not fixed;
  2. contract;
  3. Critical by how much a viewer notices;
  4. the person's requests;
  5. High.
- **Reproduce at the person's exact place, side, action and item** before fixing.
- **Fix every similar case:** every corpse, every load position, every clip of that kind, every prop from that placement code.
- **Prove each fix at the person's moment**, with a free-camera still or a 12-frame strip from the same view, before and after. For anything with sides, show left, straight-on and right. For motion, show 12 frames, never one still. No autoplay for a check.
- **Make sure their build has it:** build READY and commit. If their editor is open, tell them to close and reopen it (Live Coding does not bring new assets or clips). Check re-imported assets in game.
- **Report:** the table again with a status column (Fixed `<commit>` or Open and why), and what to watch for in the next recording.

## Extra checks (merged from the other PC, 22 Dec)
- **What a recording can't show:** tearing never shows, and 30 fps compression hides thin-detail flicker. When the person reports either, check the settings in `FRAME_PACING.md` and the log, not the film. A view that jumps between two frames is a camera snap (`CAMERA_TRANSITIONS.md`): check each shot change, mount and lock-on frame by frame.
- **Prove both sides.** The most repeated failure (about 15 rounds) was a fix called done and still visible in the next video, usually checked from one side only or missing from the build the person played.
- **Sound by position:** the music must keep playing everywhere the player stood, and each loud sound is compared with the music, never only the overall loudness.
- **Long videos** (over 5 minutes): one frame a second, and say how far you are every few minutes.
