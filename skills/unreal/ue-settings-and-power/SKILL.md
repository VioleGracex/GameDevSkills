---
name: ue-settings-and-power
description: "Settings menus and optimization in Unreal: sliders that do nothing, sound too quiet, 60 fps that is not smooth, high power use. Load before writing a settings menu or giving a build to anyone."
---

# Settings and power

Read `_reference/rules/SETTINGS_OPTIMIZATION.md`: the causes, the menu rules, the power rules, how to measure, and the checklist to pass before a build leaves the PC.

Order of work:
1. **Reproduce it in the packaged build**, from the pause menu, with the player's own words as the test. The editor hides these faults.
2. **Measure before changing anything.** `python scripts/frame_csv.py <file.csv> [more.csv]` (beside this file) prints frame times (p50, p95, p99, longest), what the GPU spends its time on and what the game thread spends its time on.
3. **Fix the largest cost first**, one change at a time, and measure the same spot again. Keep a change only if the numbers move and a still from the play camera looks the same.
4. **Tick the checklist.** Say plainly what was not measured. Milliseconds are not watts.

Related: `FRAME_PACING.md` (vsync, tearing, blur), `PRELOAD.md` (first-use stutter), `ue-tool-unreal-insights` (what one long frame is made of), `ue-audio-system`, `UI_RULES.md` (how sliders look).
