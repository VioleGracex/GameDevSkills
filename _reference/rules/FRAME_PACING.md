# Tearing, judder and blur in motion (every game; person's rule, 16 Dec)

The person sees tearing, jerky camera movement and smeared or blurry motion when they play. Recordings and off-screen captures often look clean, so the person's own eyes are the proof, never a clean film.

## What went wrong (9 to 16 Dec)
| Where | What the person saw | Cause | What fixed it |
|---|---|---|---|
| BalloonCorps | "error with vsync or tear or artifacts", "grass flicker and tear no visible in video but i see when i play" | The project's config forced vsync off, which outranked vsync turned on in code. The grass flickered under TAA | `r.VSync=1` in config; TAA swapped for TSR with flicker rejection (af6455f) |
| TerracottaTail | "tear or vsync issue and mouse damping issue" (16 Dec) | In progress in that lane | |
| SmudgeAndSheaf (moderator) | "the game quality ... is too blurry", "the white dust looks like blurry blobs" | Soft upscaling and blurry effects | Native resolution, sharper effects |
| BalloonCorps | "too much blur" | The tilt-shift depth of field blurred the play area | Blur only at the far top and bottom edges |
| SixChargesOfPowder | "fix outline when i move free camera i see it and blurr noise" | A 55 % wide watercolour blur, plus a paper texture fixed to the screen that crawled in motion; ink-pass UVs wrong when the buffer was bigger than the view | Blur cut to 22 %, a third of the jitter, the engine's own UV conversion |
| PowderBelow (moderator) | "camera is jittery ... lil jerky" | Undamped follow (see `CAMERA_TRANSITIONS.md`) | Smoothing |

## Why the person sees what a recording doesn't
- **Tearing.** The monitor shows the top of one frame and the bottom of the next. A recorder grabs whole frames, so it never records a tear.
- **Thin-detail flicker.** Flicker at 60 fps on a live screen is smoothed away by 30 fps compression.
- **Judder.** It comes from uneven frame timing, for example a 60 fps cap on a 144 Hz monitor where frames show for 2 or 3 refreshes. Machine load (builds during play) adds hitches; see `RECORDING_HOLD` and `VIDEO_REVIEW.md` C.

Never answer "I can't see it in the video". Check the settings below and the log.

## Settings every game has (`python _tools/fps_cap.py check|apply [Game]`; `editor_ready.py build` applies them)
| Setting | Where | Why |
|---|---|---|
| `t.MaxFPS=60` | `DefaultEngine.ini [SystemSettings]` | 60 fps cap (CLAUDE.md) |
| `r.VSync=1` | `DefaultEngine.ini [SystemSettings]` | No tearing |
| `bUseVSync=True`, `FrameRateLimit=60.000000` | `DefaultGameUserSettings.ini` and `Saved/Config/*/GameUserSettings.ini` | `UGameUserSettings::ApplySettings()` sets `r.VSync` from `bUseVSync`, which defaults to **false** (engine `GameUserSettings.cpp:528`). Any settings menu that applies its settings switches vsync off otherwise |
| `bSmoothFrameRate=False` | `DefaultEngine.ini [/Script/Engine.Engine]` | No 30–121 smoothed range |
| `r.DefaultFeature.MotionBlur=False`, `r.MotionBlurQuality=0` | `DefaultEngine.ini` | No smear on camera turns or fast moves |

## In code
- **Never switch vsync off.** That means no `SetVSyncEnabled(false)`, no `r.VSync 0` in exec commands, and no menu default of off. A settings menu may offer vsync, but it defaults to on. A frame-limit option never goes above 60.
- **Every post-process volume or camera that sets motion blur keeps it at 0:** `bOverride_MotionBlurAmount=true; MotionBlurAmount=0`.
- **Anti-aliasing is TSR** (`r.AntiAliasingMethod=4`, `r.TSR.ShadingRejection.Flickering=1`). Never TAA (2): it ghosts and flickers thin detail. Sharpen stays 0 (`FLICKER_PREVENTION.md`).
- **Render at native resolution:** `r.ScreenPercentage=100` at 1080p, with no dynamic resolution. Upscaling below native is the "too blurry" the moderator rejected.
- **No full-screen blur filter.**
  - Depth of field or tilt-shift blurs only the outer edges, at most the outer 15 % top and bottom, and never the play area or the hero.
  - Painterly blurs stay light (≤ 25 % mix).
  - A screen-fixed grain or paper texture moves with the world, or stays below what reads as crawling noise in a pan.
- **Screen-space passes read the screen with the engine's own UVs** (ViewportUV / `ScreenPosition`), never `SceneTexture` UVs that assume the buffer equals the view. Off-screen captures hide this; the editor and free camera show it.
- **Mouse look is raw.**
  - No smoothing or damping on mouse input: `bEnableMouseSmoothing=False` in `DefaultInput.ini`, and no lerp on the control rotation.
  - Smoothing belongs on the camera's follow (`CAMERA_TRANSITIONS.md`), never between the mouse and the aim.
  - The sensitivity rule in `UI_RULES.md` still holds.

## Checks
- **Log:** the game's log at start shows the vsync state and a 60 fps cap. Search it for `VSync` and `MaxFPS`.
- **Live check, in place of a film:** the person's eye at 60 Hz. A frame-time trace (`stat unit`, or `-ExecCmds="stat dumphitches"` with `_tools/perf_hitch/hitch_check.py log`) shows even 16.7 ms frames while panning.
- **Pan check:** `_tools/shimmer/pan_flicker.py` on a camera pan, for flicker and crawl (`FLICKER_PREVENTION.md`).
- **On a monitor above 60 Hz,** a 60 fps cap can judder. Tell the person and suggest 60 Hz, or a G-Sync or FreeSync window, for recording. Never raise the cap.
