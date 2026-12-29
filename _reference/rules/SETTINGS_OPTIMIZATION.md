# Settings and optimization: common issues (every game; person's rule, 30 Dec 2026)

Read before writing a settings menu, before a game leaves this PC (friend ZIP, submission), and on any report of "too quiet", "slider does nothing", "not smooth" or "takes a lot of watt".
Source: The Tide in Her Mirror, tested by a friend from a packaged build on 29 Dec (P-1230-003147). Everything below had passed our own checks. **State of each fix:** written in Tide's code on 30 Dec, not yet confirmed in the running game. Update this file when it is.

## What the player said, and why
| # | What the player saw | Cause | Fix |
|---|---|---|---|
| 1 | "settings audio slider do not work" | The volume was applied by the game mode's tick, which sleeps while the game is paused, and the background loops were paused too. In the pause menu there was nothing to hear and nothing that changed. One-shot sounds only read the volume when they start | The Volume slider sets the main submix (`FAudioDevice::SetSubmixOutputVolume`), which works at once and on every sound. The slider calls the audio update itself. Loops that should be heard in the menu have `bIsUISound = true`. Moving Volume or Effects plays a short sample |
| 2 | "sounds are too quiet" | Default sliders multiplied each other: 0.8 x 0.7 left music at 56 %, 0.8 x 0.9 left effects at 72 %. Earlier the house measured -30 LUFS | Volume starts at 1.00. A limiter on the main submix lets the mix be loud without crackling. Target -20 LUFS, measured over a whole run |
| 3 | New defaults never reached players who already had the game | The saved file keeps the old numbers, and a saved value beats a default | When a default or the meaning of a slider changes, give the saved key a new name, or raise a settings version and reset only that key |
| 4 | "fps is 60 but there is problem with framing" | The average was 60, but the time between frames was uneven: in one part 53 of 1,795 frames took over 20 ms, p99 22.8 ms, longest 49 ms (other games were building on the PC at the time, which can add long frames). The game moves things by that uneven time | Find the long frames first (`PRELOAD.md`, `hitch_check.py`). Then even out the step: a `UEngineCustomTimeStep` that paces to 60 and hands out a smoothed time (`TideInHerMirror/Source/TideInHerMirror/TMTimeStep.*`). It must stand aside for fixed-step captures |
| 5 | "takes alot of watt" | Work done every frame that nobody sees. Biggest costs: UI painting 1.74 ms, the largest single game-thread cost; lights and shadows 2.5 ms of the 5.9 ms GPU time. Also a search through every actor each frame for the water, and a hidden character that kept ticking. **Watts were not measured, so no share of the power is proven** | See "Power" below |

## Settings menu: rules
- **Every control changes something the player can see or hear within 0.1 s, with the game paused.** If it needs a restart, the menu says so.
- **Sliders are tested from the pause menu, not only the title.** The pause menu is where they broke.
- **0 is silence, 1 is full, and halfway sounds about half as loud.** A straight multiplier does not do that: square the slider value.
- **Never offer a switch the config overrides.** With `r.VSync` in `DefaultEngine.ini [SystemSettings]`, Unreal ignores `bUseVSync` (`GameUserSettings.cpp`, `ApplyNonResolutionSettings`), so a V-sync switch in the menu would do nothing. Our games keep vsync always on: leave the switch out.
- **Quality really changes the cost.** Compare GPU time on Low and Epic in the heaviest room. If they are nearly the same, the setting is a label.
- **Values survive a restart of the game,** and a value from an older version still makes sense (row 3).

## Power
A capped game still burns power for every millisecond it works. 60 fps is not proof that it is cheap.
1. The 60 fps cap holds everywhere: title, pause, end screen, loading, and with the window in the background. An uncapped menu is the classic cause of a loud fan.
2. No search through all actors in a tick (`TActorIterator`, `GetAllActorsOfClass`). Find once, keep weak pointers, and write a position only when it changed.
3. What is hidden or in another room does not tick, animate, cast shadows or play. Hide **and** stop: `SetVisibility(false)` alone keeps the tick and the animation running.
4. UI that has not changed is not painted again from scratch. Cache text sizes and still panels.
5. Shadowed lights: about six at once. Small lights get a short radius, and lights in closed rooms are off.
6. Remove looks nobody would miss: take one effect out, compare two stills from the play camera, keep the cheaper one if you see no difference.
Never pay for power with the look: no lower resolution, no blur, nothing that brings flicker back.

## Measure (about a minute each)
- **Frame times and costs:** run the game hidden with
  `-RenderOffscreen -ResX=1920 -ResY=1080 -nosound -unattended -DisablePlugins=XInputDevice -autoplay -csvCaptureFrames=3000 -dpcvars="r.GPUCsvStatsEnabled=1"`,
  then `python .claude/skills/ue-settings-and-power/scripts/frame_csv.py <file.csv>`. Send the run through `heavy_lock.py`.
- **Watts (NVIDIA):** `nvidia-smi --query-gpu=power.draw,utilization.gpu,clocks.sm --format=csv -l 1` for 30 s on the desktop, the title, the pause menu and the heaviest room. Compare before and after on the same spot with nothing else running. At low clocks the same work takes more milliseconds, so watts and milliseconds are read together.
- **Measure with nothing else heavy running,** or say in the report that something was: builds in other lanes add long frames.
- **An off-screen run does not show what the monitor shows.** The person's eyes, on the packaged build, decide whether it feels smooth.

## Checklist before a build leaves this PC (each can fail)
- [ ] In the **packaged** build, in the pause menu: Volume, Music and Effects each change what is heard at 0, 0.5 and 1.
- [ ] Volume 0 is silent. A whole run is about -20 LUFS with no clipping.
- [ ] Started once with no saved settings and once with the previous version's: sensible values both times.
- [ ] Every other setting visibly changes something and is still there after a restart.
- [ ] Frame times in the heaviest room: p95 under 18.5 ms, p99 under 20 ms, none over 33 ms after the first 5 s. These limits are our starting point, not a standard.
- [ ] The title and pause menus stay at 60 fps or below and use no more power than play does.
- [ ] No `TActorIterator` or `GetAllActorsOfClass` inside a function that runs every frame.
