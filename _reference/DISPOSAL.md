# Disposal: moving a finished game off D:

Use when a game is **finished** (accepted, or the person says it is done) and D: needs space.
Tool: `python _tools/disposal.py <Game>` (dry run) → `--apply`.

## Keywords the person can type
| Type this | Claude does |
|---|---|
| `dispose drives` | shows the external HDDs and which one gets used (most free space) |
| `dispose <Game>` | **dry run**: git check + what would be kept, recycled and moved. Changes nothing |
| `dispose <Game> apply` | does it, **only if git is committed and pushed** |
| `dispose <Game> force` | does it even if git is not clean/pushed (the person's own word "force" only) |
| `restore <Game>` | robocopy it back from `<HDD>:\UnrealArchive\<Game>` to `D:\UnrealProjects\`, then `editor_ready.py build` |

## Step 0: always first: GitHub check
Before anything, Claude reminds the person: **"Is everything committed and pushed on GitHub?"**
The script checks: a git repo, no uncommitted files, a remote exists, no commit on any branch missing from the remote.
Any fail → **REFUSED**. Fix: open GitHub Desktop → commit → Push origin (or Publish repository). Only the person typing `force` overrides it; never force on Claude's own choice.

## What happens (apply)
1. **Drive:** the USB external disk with the most free space (TOSHIBA `H:` or WD Elements `G:`; letters change, so go by the disk name). Both disks use one folder name, `UnrealArchive`; the old `Finished_Unreal_Projects` on TOSHIBA is gone (person, 26 Dec). None plugged in → stop.
2. **YouTube dev content kept:** newest 6 videos under 300 MB (+ any `submission`/`final` video), and 40 screenshots spread over the whole development timeline → copied to `<HDD>:\UnrealArchive\_YouTubeDevContent\<Game>\videos|screenshots\`.
   **Dev story, never thinned (person's rule, 10 Dec):** `Docs/coordination/` (kanban `tasks.json`, `kanban.html`, submit page, every card screenshot), `Concept/` (Gemini art) and `_prompts/` move with the game untouched, and a full copy goes to `_YouTubeDevContent\<Game>\dev_story\`, for YouTube videos about specific tasks the AI did.
3. **Recycle Bin (not deleted for good):** every other video (big ones first), the other screenshots, and caches (`Intermediate`, `DerivedDataCache`, `Saved/Logs`, `Saved/Crashes`, `Saved/Autosaves`, `_work`). Includes `D:\Videos\autoplay\<Game>_*`.
4. **Never touched:** `Content`, `Source`, `Config`, `Plugins`, `asset-library`, `Submission_*`, `.git`.
5. **Move:** `robocopy /E /MOVE` the game to `<HDD>:\UnrealArchive\<Game>`; stops if the target exists or a file is locked (Unreal open).
6. **Log:** a line in `<HDD>:\UnrealArchive\DISPOSAL_LOG.txt`.

## Rules for Claude
- Always run the dry run first and show the person its summary; `apply` only after they typed it.
- Never dispose a game another session is working on, or one open in Unreal.
- Empty the Recycle Bin only when the person asks.
- Change the keep numbers at the top of `_tools/disposal.py` (`KEEP_VIDEOS`, `KEEP_SHOTS`, `BIG_VIDEO_MB`).
