# Settings and optimization: common issues (every game; person's rule, 30 Dec 2026)

Read before writing a settings menu, before a game leaves this PC (friend ZIP, submission), and on any report of "too quiet", "slider does nothing", "not smooth" or "takes a lot of watt".
Source: The Tide in Her Mirror, tested by a friend from a packaged build on 29 Dec (P-1230-003147). Everything below had passed our own checks. **State of each fix:** confirmed on 30 Dec in the packaged build, from the pause menu, except where a row says otherwise. Nobody has listened to it or watched it on a monitor yet: sound was measured from recordings and frames from hidden runs.

## What the player said, and why
| # | What the player saw | Cause | Fix |
|---|---|---|---|
| 1 | "settings audio slider do not work" | The volume was applied by the game mode's tick, which sleeps while the game is paused, and the background loops were paused too. In the pause menu there was nothing to hear and nothing that changed. One-shot sounds only read the volume when they start | The Volume slider sets the main submix (`FAudioDevice::SetSubmixOutputVolume`), which works at once and on every sound. The slider calls the audio update itself. Loops that should be heard in the menu have `bIsUISound = true`. Moving Volume or Effects plays a short sample. **Confirmed:** Volume 1 / 0.5 / 0 = -22 / -34 dB / silence. **This was not enough for Music and Effects:** each was hidden under the other. On the Effects row the music now drops and the room is raised; on the other rows the music leads. Music -26 / -32 / -33 dB, Effects -24 / -34 / -44 dB |
| 2 | "sounds are too quiet" | Default sliders multiplied each other: 0.8 x 0.7 left music at 56 %, 0.8 x 0.9 left effects at 72 %. Earlier the house measured -30 LUFS | Volume starts at 1.00. A limiter on the main submix lets the mix be loud without crackling. Target -20 LUFS, measured over a whole run. **Confirmed:** -17.6 LUFS, peak -0.1 dB, nothing clipped. **The limiter did nothing at first** (peaks +4.3 dB, 10,250 clipped samples): creating the effect copies the preset's `Settings` over what `SetSettings` gave it, so set both |
| 3 | New defaults never reached players who already had the game | The saved file keeps the old numbers, and a saved value beats a default | When a default or the meaning of a slider changes, give the saved key a new name, or raise a settings version and reset only that key |
| 4 | "fps is 60 but there is problem with framing" | The average was 60, but the time between frames was uneven: in one part 53 of 1,795 frames took over 20 ms, p99 22.8 ms, longest 49 ms (other games were building on the PC at the time, which can add long frames). The game moves things by that uneven time | Find the long frames first (`PRELOAD.md`, `hitch_check.py`). Then even out the step: a `UEngineCustomTimeStep` that paces to 60 and hands out a smoothed time (`TideInHerMirror/Source/TideInHerMirror/TMTimeStep.*`). It must stand aside for fixed-step captures. **Result:** packaged parlour p95 18.0, p99 19.3, longest 28 ms, 11 of 1,795 over 20 ms; mirror room 18.3 / 19.9 / 29.7. When other programs pushed the processor to 85 % the same room had p99 25.8 and one frame of 107 ms: a busy PC still shows |
| 5 | "takes alot of watt" | Work done every frame that nobody sees. Biggest costs: UI painting 1.74 ms, the largest single game-thread cost; lights and shadows 2.5 ms of the 5.9 ms GPU time. Also a search through every actor each frame for the water, and a hidden character that kept ticking. **Measured since (RTX 2060, 1080p):** cheaper reflections, skin, corner shading, glow and light range at Epic took the parlour from 84 to 72 W and the mirror room from 80 to 73 W, back to back, with no visible difference. Later runs of the same build read 67 to 78 W because other programs used the card too: only back-to-back runs compare | `Config/DefaultScalability.ini`, not `DefaultEngine.ini`; see "Power" below |
| 6 | Not reported, found by the checklist: the packaged game crashed on "Light the Candle" | The button's code opened another screen, which deleted the menu and the running code with it. The editor hid it | Run a copy of the callback (`LESSONS.md`, "Menu callbacks") |
| 7 | Not reported: Resolution did nothing in full screen and was forgotten at restart | Full screen here is a window the size of the screen, and Unreal ignores the chosen size for it | Draw the picture at chosen height / screen height percent, save the choice under our own key, list only sizes up to the player's screen |
| 8 | Not reported: Quality Low made the dark hall look lit | Unreal's Low turns off shadows, corner shading and the dark edges of the picture | Keep those three at every level in `DefaultScalability.ini` |

## Settings menu: rules
- **Every control changes something the player can see or hear within 0.1 s, with the game paused.** If it needs a restart, the menu says so.
- **Sliders are tested from the pause menu, not only the title.** The pause menu is where they broke.
- **0 is silence, 1 is full, and halfway sounds about half as loud.** A straight multiplier does not do that: square the slider value.
- **Never offer a switch the config overrides.** With `r.VSync` in `DefaultEngine.ini [SystemSettings]`, Unreal ignores `bUseVSync` (`GameUserSettings.cpp`, `ApplyNonResolutionSettings`), so a V-sync switch in the menu would do nothing. Our games keep vsync always on: leave the switch out.
- **A cvar in `[/Script/Engine.RendererSettings]` or `[SystemSettings]` beats the Quality setting.** Put looks that Quality should change in `Config/DefaultScalability.ini`.
- **`GetOverallScalabilityLevel` answers "custom" (-1) as soon as the picture size is not the level's own.** Read one group instead, for example `GetShadowQuality`.
- **In `GameInstance::Init` the user settings ignore quality changes** (the engine has not started). Call `Scalability::SetQualityLevels` directly.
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
- **Sound:** Unreal's own submix recorder listens before the output volume, so Volume 0 looks loud in it. Use an `ISubmixBufferListener`.
- **Low against Epic (Tide, parlour):** GPU 4.5 against 5.2 ms, 32 against 67 W, in runs minutes apart with a build on the PC.
- **Title and pause (Tide):** 56 W and 54 W, against 67 to 78 W in play.
- **Measure with nothing else heavy running,** or say in the report that something was: builds in other lanes add long frames.
- **An off-screen run does not show what the monitor shows.** The person's eyes, on the packaged build, decide whether it feels smooth.

## Checklist before a build leaves this PC (each can fail)
Ready-made in TideInHerMirror: `Tools/house/mix.sh <name> <exe>` (sliders), `Tools/house/set.sh <name> <exe>` (all other settings, first start, older settings file), `Tools/zip_friend.py` (ZIP). They need a Development build: package with `-clientconfig=Development+Shipping` and leave the Development files out of the ZIP.
- [ ] The **packaged** Shipping game, unpacked from the ZIP, starts from its own launcher and plays past the first menu.
- [ ] In the **packaged** build, in the pause menu: Volume, Music and Effects each change what is heard at 0, 0.5 and 1.
- [ ] Volume 0 is silent. A whole run is about -20 LUFS with no clipping.
- [ ] Started once with no saved settings and once with the previous version's: sensible values both times.
- [ ] Every other setting visibly changes something and is still there after a restart.
- [ ] Frame times in the heaviest room: p95 under 18.5 ms, p99 under 20 ms, none over 33 ms after the first 5 s. These limits are our starting point, not a standard.
- [ ] The title and pause menus stay at 60 fps or below and use no more power than play does.
- [ ] No `TActorIterator` or `GetAllActorsOfClass` inside a function that runs every frame.
