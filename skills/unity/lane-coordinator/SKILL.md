---
name: lane-coordinator
description: "Lanes and the heavy queue: long waits, slow PC, \"how long will this take\". Load before queueing more than one heavy job."
---

# Sharing the PC with the other sessions

Unity and Unreal jobs wait in **one** queue. **Read** `D:/UnrealProjects/.claude/skills/lane-coordinator/SKILL.md`, "Look first" and "Rules for every lane"; run its commands from `D:/UnrealProjects`.

**For Unity**
- Every batch run: `python D:/UnrealProjects/_tools/heavy_lock.py --game <Project> -- "D:/Unity/<version>/Editor/Unity.exe" -batchmode ...`. One run per call.
- **Put work together:** one `-executeMethod` that rebuilds, tests and takes all pictures beats three starts; each start costs a minute or more of import and domain reload.
- **Never two runs on one project,** and none while it is open in the Editor: Unity stops at once. A leftover `Temp/UnityLockfile` that nobody holds is harmless.
- **The first run of a project** (no `Library/`) or a new package imports everything: pass `--max-min 90` before the `--`.
- `-runTests` ends Unity by itself: never add `-quit`, or the tests don't run.
- The person's open Editor is outside the gate and comes first.

## Full description (for search)
Load when Unity work has to share this PC with other game sessions - before queueing more than one Unity batch run, build, Blender job or render, when a job waits long, when the PC is slow, or when someone asks how long something will take. Shows the live queue, expected waits and time estimates.
