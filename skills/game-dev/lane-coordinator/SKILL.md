---
name: lane-coordinator
description: "Lanes and the heavy queue: long waits, slow PC, \"how long will this take\". Load before queueing more than one heavy job."
---

# Lane coordinator

Many sessions, one PC (6 cores, 47 GB RAM, one 6 GB graphics card). The gate (`_tools/heavy_lock.py`) decides who runs. This skill shows where time goes and how each lane keeps moving meanwhile.

## Look first
| Question | Command (from `D:/UnrealProjects`) |
|---|---|
| What runs, who waits, when does each start, what should change | `python _tools/lane_coordinator.py` |
| Waits, run times, cores, memory, failures per kind of job | `python _tools/lane_coordinator.py --stats 24` |
| How long card work and small edits really take | `python _tools/lane_coordinator.py --cards 14` |
| Expected wait and run of a job before queueing it | `python _tools/lane_coordinator.py --eta <Game> -- <command>` |

The report only reads. "(guess)" means there is no history for that job yet. Every finished job is logged in `_tools/heavy_lock/jobs.jsonl`.

## Rules for every lane
1. **One gate call = one build, capture or bake.** A script with six captures holds a slot for an hour while three-minute jobs wait.
2. **One run per build.** Collect every shot and check that needs the same build into one game run, before queueing it.
3. **Build only a finished batch of edits.** Queue at most the next two jobs. A capture queued before its build is wasted.
4. **Work while waiting.** Queue in the background, then take the next card that needs no heavy job: code, layout data, UI text, reading frames, card notes. End the turn only when no such card is left; the finished job wakes the session.
5. **Drop stale jobs.** If later edits make your own waiting job useless, stop it (your own task only) and queue the new one.
6. **Never poll.** No loops around `--status`, no repeated process scans. On 22 Dec, 11 waiting jobs that scanned all processes used two thirds of the PC.
7. **Give estimates from data:** `--eta` for jobs, `--cards` for edits. Say "about", and name the wait apart from the work.

## Rules for the coordinator (the main session)
1. Run the report when the person asks about speed, when a lane reports a long wait, or when a lane hands over. Not on a timer.
2. Act on the `CHANGE` list, biggest loss first: message the lane that owns the job once, with the exact change. Don't message lanes that need to change nothing: every message costs them a turn.
3. **Theirs, not yours:** priorities (High, Low, Pause) are the person's. Never stop, kill or restart another session's job; tell its lane.
4. If the processor is full, read "processor users" before blaming the games. If one of our tools is on top, fix the tool.
5. If the queue is long but the PC is idle, look for a job "outside the gate" or a job far over its usual time.
6. The end-of-turn anatomy check stops a lane only for games it edited, built or checked in the last two days. The report's `ANATOMY GAPS` covers every game: if a gap has no lane working on it, tell the person.
7. Report to the person: what was slow, what changed, the measured before and after. No raw tables.

## How the gate orders jobs
- Two heavy slots, plus one for Blender. A start needs 8 GB free RAM (Blender 4 GB).
- Order: priority set by the person, then games with nothing running, then (waited + expected) / expected. Short jobs pass long ones, and long ones still get their turn.
- Waiting jobs switch to a changed `heavy_lock.py` by themselves. Test a change in a copy of the folder first (its queue is separate), and replace the file in one step.
- Raise the number of slots only on evidence from `--stats` (cores and peak memory per job), and only if the person agrees: their rule is two games at once.

## Full description (for search)
Coordinate several game sessions (lanes) that share this PC's heavy queue, processor, memory and graphics card. Load it when lanes wait long, the queue looks stuck, the PC is slow, someone asks "how long will this take", before queueing more than one heavy job, or when the main session decides which lane does what next. Includes the live queue report, job and card timing statistics, and time estimates.
