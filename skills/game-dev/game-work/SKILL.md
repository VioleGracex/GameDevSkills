---
name: game-work
description: "Work on one game from its kanban: /game-work <Game>."
---

# /game-work <Game>

The argument is the game's folder name in D:/UnrealProjects (e.g. `SkimmingForTheSpring`). If it is missing, list the
folders that have `Docs/coordination/tasks.json` and ask which one.

The split saves Claude tokens. **Claude:** game plan, level layout, 3D models, rigs, hand-keyed animation, level build
and import, materials that set the look, core gameplay C++, and judging real frames. **Gemini** (`/game-work` in
Gemini, same kanban): UI art, portraits, audio, fonts, README, manifest and CREDITS, kanban
upkeep, packaging checks, running scripts that already exist, and small exactly-specified code edits.
D:/UnrealProjects/CLAUDE.md still applies; where it asks for extra QA, films or reviews, these token rules win unless
the user asks.

## 1. Read the state (cheap)
- `<Game>/Docs/coordination/tasks.json`: the cards. A card's `owner` is "Claude" or "Gemini" (missing means Claude).
- `<Game>/Docs/plan/GAME_PLAN.md` and `<Game>/Docs/coordination/CHECKLIST.md`: read only the sections you need.
- `git -C <Game> log --oneline -8` to see what changed since the cards were written (Gemini may have finished some).
Do not re-read source files you only need a line of: Grep first, then a targeted Read.

## 2. If the game has no plan yet
Write `<Game>/Docs/plan/GAME_PLAN.md`, short and exact:
- premise and story beats; the core loop second by second; 3-4 sections plus the finale; win, lose and score
- camera per phase
- level layout as a coordinate table (cm, +X forward, +Z up) with a top-down map
- every model with size, pivot, material slots and the script that builds it
- every animation clip with length, loop, key poses, frame numbers and the events the C++ needs (release, contact)
Then add the cards (step 4) and stop once: show the plan summary and the card list.

## 3. Do Claude's cards
Take the Claude cards in order: "doing" first, then "todo". Set each to "doing" with `start` HH:MM and `est_min`
before the first edit. Usual order for a new game:
1. Hero model and clips (Blender by script, `Tools/*_build.py`, to the full CLAUDE.md character bar).
2. Set-piece and environment models.
3. Level build and import (content script).
4. Core C++.
5. Look pass from real frames.
For each card:
- Finish it, build with `python D:/UnrealProjects/_tools/editor_ready.py build <Game>` to READY when C++ changed.
- Look at one real game frame for any visual change.
- Set the card to "merged" with `took_min` and a one-line note, and tick CHECKLIST.md.
- Make a local commit.

## 4. Write Gemini cards instead of doing easy jobs
When a job is on Gemini's list, don't do it. Add a card to tasks.json:
`{"id": "GM-<n>", "owner": "Gemini", "title": "[Gemini] <title>", "status": "todo", "est_min": <n>, "note": "spec: Docs/plan/GEMINI_TASKS.md#GM-<n>"}`
Write its full spec under `## GM-<n>: <title>` in `<Game>/Docs/plan/GEMINI_TASKS.md`, in the format of
`D:/UnrealProjects/_reference/workflow/GEMINI_TASK_TEMPLATE.md`. The spec must stand alone, because Gemini cannot see
this chat: exact input and output paths, sizes, names, rules, and a checkable "done when".

## Token rules
- Lean reads only. Never re-read a file you wrote this session, never survey the repo, and never re-plan solved problems.
- Images: one cropped JPG under 1280 px per question; a contact sheet only to compare frames.
- At most 2 subagents, only for long Blender builds that run alongside your work, each with a short, complete brief.
- Run long jobs in the background and wait for the notice. Never poll.
- No QA suites, films or reviewer agents unless the user asks.
- Every heavy job goes through `python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- <cmd>`.
- Run `python D:/UnrealProjects/_tools/kanban.py <Game>` after every card change.
- End each turn with a short report: cards done, paths, what to check, the next Claude card, and the Gemini cards now waiting.

## Full description (for search)
Work one Unreal game in this folder from its kanban, under the Claude/Gemini split. Use when the user types /game-work <Game> (or "work on <Game>"). Claude takes the cards owned by Claude (plan, level layout, 3D models, rigs, animation, look, core C++) and writes Gemini cards for the easy jobs.
