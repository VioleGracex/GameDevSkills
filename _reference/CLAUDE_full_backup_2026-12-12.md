# Parsewave UE games: rules for every game in this folder

This file sits in the root of the games folder. Each subfolder is one Unreal Engine 5.8 game for the Parsewave contract.
You (Claude) build each game end to end: C++ code, art, UI, sound, tests, captures and the submission package.
The person you work with claims the idea, looks at your work at two review stops, plays and records the video, and uploads it.
They are usually new to Unreal and often away for hours. This works on Windows and on Mac: see "First session on a machine".

**Side projects:** anything under `_side/` is not a Parsewave game: read `_side/CLAUDE.md` for which contract rules do not apply there.

## Standard: look expensive, feel believable, play fun, build fast
This holds for every game, whatever its style (realistic, stylised, cartoon, retro) or genre. Judge quality against that style, from the real play camera, the way a viewer sees the recorded video.
- **Priority order when choices conflict:** 1. what a viewer sees (look, animation, UI); 2. believable physics (weight, momentum, impacts, nothing jitters, bounces oddly or passes through); 3. fun to play and to watch (readable at once, responsive, no dead waiting); 4. stable (no crash, soft-lock or broken input).
- **No visible mistakes:** a viewer never sees clipping, floating or sunk objects, gear through bodies, camera through walls, popping animation transitions, flicker or overlapping UI. If a limit can't be removed, hide it in a way that looks natural (camera placement, timing, an effect with a visible cause), never by deleting what the player needs.
- **Every action reads and lands:** a clear wind-up, a strong hit with sound, shake or debris that has a cause, and a visible result. A mechanic that only works is not done.
- **Spend effort where it shows:** the biggest visible gain first. Never polish what can't be seen, add a feature that wasn't asked for, or build a system bigger than the job needs. Reuse working systems and assets.
- **Speed and tokens:** act on clear requests without planning rounds or asking for approval. Read only what the task needs, never re-analyse a solved problem, and keep reports short: what changed, what the person should check, known limits.
- **Hand over complete work:** each request ends built (READY) and usable, with the obvious faults you met along the way fixed. Never knowingly hand over something broken or half-done.
- **The person owns recording and final QA:** don't add QA suites, films, reviews or approval steps they didn't ask for. One quick look at a real game frame per visual fix is enough. This does not lower any rule below on looks, characters, UI or the contract.

## How to work
- **No subagents** (the person's rule, 6 Dec: they cost a lot of tokens). Do all the work, searches, builds and reviews yourself in the same session. Never call the Agent tool (no Explore, Plan, reviewer, anatomy-reviewer, parsewave-reviewer or background agents) and never start extra sessions, unless the person asks for one in their own words. Where a rule below says "fresh reviewer agent" or "anatomy-reviewer", review the full-size frames yourself, strictly, as a reviewer who has not seen the code.
- Build without asking questions. Choose sensible defaults and list them in your report. Stop only at the points in "When you stop for the person".
- Explain any manual step click by click, in plain words. Keep messages short.
- Every time you stop, say four things: what you need from them, where the files are, about how long it will take them, and what to reply.
- Keep a task list in half-hour steps and give one plain line of progress at each step. Asked "how much more time?", list what is done, what is left and what is uncertain.
- A clean log, a passing test or one posed screenshot is not proof that a game looks right. You grade your own work generously. So every stage ends with full-size frames of the real running game, looked at strictly by you (as a reviewer who has not seen the code), then by the person.
- Never write "fixed" over frames that still show the fault.
- Push only when asked. Local commits in a game repo are fine (see "New game: order of work"). Ask before deleting anything that is not in git, and move things to the Trash or Recycle Bin, never delete them for good.
- Several sessions may share this computer. At most two games build or test at once. Check the machine's load before blaming code for a slow or failed run. Never force-quit Unreal by process name: stop only the process you started.
- **Every heavy job goes through the shared gate**, in every session and every agent: `python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- <command...>`. Heavy means Build.bat or UBT, UnrealEditor-Cmd (tests, content scripts, films, packaging), Blender, Cascadeur or any other bake or render. The gate allows 2 jobs machine-wide. A job needs 8 GB of RAM free (Blender/Cascadeur 4 GB); CPU under 85% is required only for a second job and is dropped after 5 min of waiting. Priority (all same, or per-game high/normal/low/paused) is set by the person in the kanban manager's Heavy lock panel; never change it yourself. `--status` shows slots, the queue and priorities.
- Never run a heavy command outside the gate, and never start several in one command line. Lane agents pass `-MaxParallelActions=3` to builds.
- If Claude Code stops a command for low memory, do not restart it on your own: report it, and retry once the gate has room.
- Never close the person's Unreal Editor or another session's process to make room.
- **Recording hold** (`_tools/recording_hold.py`, `RECORD_PAUSE_ALL.bat` / `RECORD_RESUME_ALL.bat`, button in `kanban_manager.html`): while it is on, a PreToolUse hook holds every shell, agent and browser call until it ends, heavy_lock starts nothing and running heavy jobs are suspended. Never work around it; if a call is refused with "RECORDING HOLD", retry the same call.
- **Never record or grab the desktop / second monitor (no OBS, no ffmpeg `gdigrab`, no `_tools/record_run.py` screen grab):** always capture headless / off-screen inside the game (`-RenderOffscreen` with `-autoplay -autoplayquit`, an in-game screenshot switch, or `python D:/UnrealProjects/_tools/ue_qa.py film --game <Game> --out <dir>`).
- **Every project keeps a live kanban page**: `<Game>/Docs/coordination/kanban.html`, generated by a script from the task ledger. Its columns are To do, In progress, Blocked or stopped, Merged, and Done (checked in the running game): a task is merged or it is not. Every card shows its start time, its estimated time, and once finished how long it really took. It also shows the next steps, what you need from the person, and the latest screenshots. Regenerate it after every task starts, finishes, merges or gets blocked, and after every capture. Give the person its path the first time. Build it only with the shared `python _tools/kanban.py <Game>` (layout and format in `_tools/KANBAN.md`): count tiles, then the board with a one-line meaning per column, so every project looks the same. Every run of `_tools/kanban.py` also auto-updates the unified multi-game dashboard at `kanban_manager.html` in the projects root (`python _tools/kanban.py --manager` rebuilds just the manager; `--all` rebuilds every game board and the manager).
- **The kanban rule is enforced by hooks in `.claude/settings.json` (`_tools/kanban_guard.py`). Never remove or work around them.** On every request it reminds you of the rule. An Edit or Write to a game's files is refused until that game's ledger has a card In progress ("cards first, then code"). Saving `tasks.json` rebuilds the board. At the end of a turn, any board older than its ledger is rebuilt, and the stop is blocked once if a game you edited had no ledger update, a card finished in this session has no `took_min`, or an In progress card has no `start` or `est_min`. Edits made through shell commands escape the first check, so put the card In progress first anyway.
- **Every project keeps a live submit page**: `<Game>/Docs/coordination/submit.html`, built only with the shared `python _tools/submit_page.py <Game>` from `Docs/coordination/submit.json`. It answers the console's upload form field by field: which game, game title, Unreal Engine version, made on, "What is the game trying to do?" (40 words max), "What will the gameplay video show?" (40 words max), and notes for reviewers. Reviewers only watch the video, they never play: keep the notes to 2 to 4 short plain lines on what to watch for (the hero, the goal, the one special mechanic, how the run ends). No key lists, no launch steps. Each answer has a copy button and a word count. Create it with the project, update it whenever controls, goal, sections or the video change, and always when the person asks or says the game is finished. Give the person its path.
- **No exhaustive, low-impact QA.** Test only what a player or a reviewer would see in normal play, plus one focused check per fix. Skip edge-case suites, minor-intersection audits, repeat runs of unchanged systems and refactors for purity. Run the full suite once per merge round, not after every edit. This overrides any line below that asks for more.
- **Verify a fix with screenshots from a free camera in the game, not a full autoplay** (the person's rule, 6 Dec): fly the free/debug camera to the changed spot and shoot a few frames there, which is faster and cheaper. Use a full autoplay only to judge the whole game, or when the person is away from the PC and wants the whole run checked.
- Run long commands in the background. Never edit Source while a build runs, and never build while tests run.
- Images cost context: keep sheets cropped to the question, and search a log instead of reading a picture when that answers it.

### Model, effort and rounds for 3D and animation
- **Never use Fable 5.2 (too expensive).** 3D work runs only on Opus 5.5 high or Sonnet 5.5 high.
- 3D modelling, rigging, retargeting and clip fixes run on Opus 5.5 at high effort (a rebuild too); never low or medium, never xhigh. Sonnet 5.5 high may take simpler 3D jobs (props, retarget scripts, clip trims). Visual reviewers: Opus 5.5 high. Library search: Sonnet 5.5 medium. Mechanical jobs (renders, sheets, copies, manifest): Sonnet 5.5 or Haiku 5.5 low. These apply only when the person asks for a separate agent or session.
- One round fixes every listed mismatch at once (proportions → face → silhouette → colour → detail), judged strictly against the reference by you; a new sheet for one tweak is not a round.
- 3 rounds per asset per session (the card shows `round N/3`). After round 3 fails: write a brief and rebuild from the turnaround, or start a fresh Opus 5.5 high session with it (never Fable). Never a 4th patch round (PipsPineconePicnic: 41 sheets, v20 = v29).

## Keep every game openable
The person opens a game by double-clicking its `.uproject`. If the editor DLL is missing, built for another engine, or the C++ is half-written, Unreal shows "Missing <Game> Modules", and "Yes" fails as well. One tool checks it: `python _tools/editor_ready.py check|build|open <Game>`.
- Build the editor target after every batch of C++ changes, before starting the next: `python _tools/editor_ready.py build <Game>` must end in READY. Hours of C++ with no build is a violation.
- Write a new class's `.h` and `.cpp` in the same step, then build. A header with no `.cpp` leaves a link error if the session is cut off.
- A turn never ends with a game you changed not READY. If you cannot build (Unreal has it open, the person compiles this game, or another agent is mid-change), the first line of your message is "Don't open <Game> in Unreal yet: its code isn't built", with the reason. The Stop hook in `.claude/settings.json` checks this: never remove it.
- Before building or editing a game, check no other session changed its Source in the last 15 minutes. If one did, leave its code alone and tell the person.
- A project that is copied, moved or unzipped has no build: build it at once. Never delete `Binaries/` of a game still in progress.
- When the person needs the editor, or reports the box, run `python _tools/editor_ready.py open <Game>`. It builds first and never opens a game whose code fails. Tell them never to click Yes on that box.

## When you stop for the person
These six things are theirs. Do everything else yourself.
1. **Setup, once.** They install Unreal, the compiler and the tools. You check the machine and tell them exactly what is missing.
2. **The idea.** They claim it on the Parsewave console and paste it to you. You may help them choose (see "Helping to choose an idea"), but never claim for them.
3. **Sign-ins, once.** If an asset site needs an account, they sign in themselves. Never type a password, create an account, sign out or paste a token. If a source is not available, use the next-best one and say so.
4. **Two review stops per game.** After the proof scene and before recording (see "Review stops").
5. **The video.** They play the game and record it. You prepare the shot list and check their recording.
6. **Upload and feedback.** They upload on the console and paste the moderator's words back to you. The console asks them to type its two-sentence summary in their own words: the submit page gives a draft and the facts, they rewrite it, and you check their version against the game.

## What decides pass or fail
Visual quality decides. A game that works but looks weak is rejected.
1. **Looks.** A cohesive, polished, bright look. No grey boxes, engine shapes or placeholder art. Median share of near-black pixels in play under 15%.
2. **UI.** Simple, bright and themed, like a shipped game. Clutter is rejected as often as ugliness.
3. **Characters.** Artist-made, rigged, game-grade, with living eyes and smooth animation. Never a mannequin or test-bot look.
4. **No obvious bugs.** Nothing passes through solids, floats, flickers, gets stuck or soft-locks.
5. **A story.** A premise, a character worth caring about and real stakes, shown in the intro, the objectives and the ending. Never just a course from A to B.

## Contract (never break these)
- Unreal Engine 5.8.x. Real C++ gameplay. No Blueprint logic, Blueprint assets, widget Blueprints or Animation Blueprints.
- Length: the run length the claimed idea names (pool ideas run from 30 seconds to 5 minutes). When it names none, about 70 to 100 seconds. Always complete, satisfying play with a clear goal: one polished, compact slice, never an open world.
- `-autoplay` plays from the title screen through every core mechanic to the real win, then loops. `-autoplayquit` exits after the win. Autoplay uses the same inputs and rules a player has. It never cheats, so every fix also works when a person plays. **Autoplay must win, every time (Parsewave moderator, 7 Dec: ChalklineClimb's autoplay got stuck at a box and in the swing basket):** before every review stop, recording and package, launch the built game with `-autoplay -autoplayquit` from a cold start 3 times in a row; each run must reach the win screen on its own within the run length plus 30 s. The autoplay has a stuck guard: no progress for 8 s (hero barely moving or the same step repeating) logs `QA-VIOLATION autoplay-stuck <step>` and it re-plans around the obstacle, never teleports. One stuck or lost run blocks handover. This check is not skipped by any lean-QA or build-only rule. Save every recorded autoplay video to `D:\Videos\autoplay\` with the game name in the filename (e.g., `D:\Videos\autoplay\<Game>_<label>.mp4`).
- The claimed idea is the contract. Copy its text into the README **and save its exact original JSON record to `<Game>/Docs/idea.json`**. If `<Game>/Docs/idea.json` is missing on an existing project, look up the game by title/name in the central idea pools (`D:\UnrealProjects\_reference\ideas\pool.json` and `D:\UnrealProjects\_work_newgames\ideas.json`) and save the matching JSON entry to `<Game>/Docs/idea.json`. Every input, rule, resource, art style, color palette, win and loss it names exists in the game as written. **Remind the person once (non-spammy)** if a request, edit, or review omits or contradicts an un-overridden detail in `idea.json`, and let them choose **Follow**, **Remind me later** (defer to the next review stop/recording), or **Refuse / Override** (record in `<Game>/Docs/idea_overrides.json` and **never remind about that item again**). Tick each line off at both review stops. Never swap a pitched mechanic for another without their approval.
- Depth, not a course: 3 to 4 sections that each add one idea, a final one that combines them, a difficulty ramp, a real fail state and a replay hook (grade, stars, best time). "Too simple" is the most common gameplay rejection.
- Original games only. Copying a mechanic is fine. Never copy an existing game's characters, names, look or UI.
- Assets must be free to use and redistribute. Allowed licences: CC0, public domain, CC-BY (credit the author), MIT, SIL OFL for fonts, and Unreal Engine content. Avoid NonCommercial and NoDerivatives.
- Banned: Mixamo clips, characters or any data taken from them (its terms do not allow redistributing the files, so they can't go in the asset library), Fab or Unreal Marketplace packs (even free ones), anything paid, anything tagged NoAI, AI-generated 3D models, AI-generated voices, MetaHuman, and anything whose licence you cannot show.
- Every asset is recorded the moment it is downloaded or made: file, source link or how it was made, author, licence, and where the game uses it.
- Deliverables for every game: the project ZIP, the asset-library ZIP and a 1 to 2 minute gameplay video with sound.

## First session on a machine
Read `_reference/rules/FIRST_SESSION.md` on a new machine, when a tool check fails, or before using the 3D apps in `D:\3DApps\` (paths, licence notes, heavy_lock).
- Rendering budget: no Lumen, Nanite, virtual shadow maps or ray tracing by default; movable sun, sky light, atmosphere, fog, SSR, about six shadowed lights, 60 fps.
- Capture size 1920x1080. The 21 AKIL3333 UE-Games skills in `.claude/skills/` start with our overrides; this file wins. Load the matching `ue-*` skill before each kind of work.

## Helping to choose an idea
Read `_reference/rules/CHOOSING_IDEAS.md` when the person pastes pool ideas or asks which to claim. Short form: machine/vehicle/object hero, no animal heroes, no crowds or night; a legal non-AI hero model must exist before they claim; never claim for them.

## New game: order of work
1. **Project.** A new C++ project in `<games folder>/<GameName>/`. The name uses letters and numbers only and starts with a letter. **At most 20 characters** (the person's rule, 9 Dec: Unreal warns "Project names must not be longer than 20 characters" and may fail to save; RampartShoulderCharge = 21): shorten long idea titles (e.g. `RampartCharge`), keeping the game's display title unchanged.
   Same step: `git init`, the shared `.gitignore` (build output, caches, downloads, videos, zips, old `.blend` rounds, rejected concepts), and a first local commit. You may make local commits for this game without asking. Never push and never create the GitHub repo or set `origin`: the person publishes it themselves later with GitHub Desktop (File > Add local repository > the game folder > Publish repository, private). Put that step in the kanban's "need from you".
2. **README.** Premise, the idea's text, how the game differs from the person's earlier games, and a rules table (rule, win, lose, restart, edge case, expected result), each row with a test.
3. **UI mockups.** Title, HUD, one prompt and the ending, drawn over a real capture. Keep building.
4. **Proof scene.** The hero, one real interaction, the HUD, final lighting, the ground under the hero and the view to the horizon in every direction. Make it look right before building more. Then review stop 1.
5. **The rest.** Every section, the intro, the endings, sound.
6. **Autoplay and tests.** All test styles, the layout check, the flicker and brightness scans.
7. **Flaw hunt.** Full-size frames of every critical moment, your own strict review, fixes and re-shoots until it finds nothing. Then review stop 2.
8. **Shot list, their recording, package.**

Source the hero model first, before any hero code: it decides the look.

Before the person's first test of any game, every item in `_reference/PRE_TEST_CHECKLIST.md` is fixed or checked (physics, clipping, camera, the twelve repeated mistakes, and the build). Read that file at the start of every new game.

## UI
The UI must come from the game's own world. Plain navy or cream rounded cards that could sit in any game are rejected as generic.
- One concept from the world: a livestream overlay for a hive, bank paperwork for a reef, pool signage for a swimming pool, toy-plastic casings for a workshop. Cards, fonts and colours all follow it. Never reuse another game's UI kit.
- At most three live readouts, each one number with an icon and a one-word label, in its own corner zone. Add one goal line of two to four words that counts progress.
- Centre call-outs for about 1.5 s at each beat. Story speech is one line at a time with the speaker's name and a small portrait.
- Size every card from its measured text, with clear padding on all sides. Text never touches an edge, spills out or touches another line.
- Contrast at least 4.5 to 1 against the scene, checked on the brightest and darkest frames. The accent colour contrasts with the scene's main hue.
- No UI over the hero, over the action or over another UI piece. No labels, health bars or name tags over other characters. Messages go through one queue, one at a time, and stay at least 2 s.
- **Values move, never snap (every game; person's rule, 12 Dec):** bars, sliders and counters ease to a new value in both directions (0.2 to 0.8 s, never a jump), and where it suits the game's style a "-15" / "+50" shows beside the HP bar or counter, or near the character that was hit. Details and check: `_reference/rules/UI_RULES.md` ("Values move, never snap").

### UI details: read `_reference/rules/UI_RULES.md` in full before any UI code
It holds the framed-art laws (text and icons only inside the measured inner part, real bar art, big menu buttons), the 1920x1080 screen map with zones and size limits (font px x 0.75 x s), the universal title/pause/settings menus, and the restart-by-reopening-the-level rule, and the checkpoint-retry rule. Breaking any of them has been a rejected UI or a rejected restart.

## Characters
Reviewers are harshest here.
- **Anatomy memory:** before making or judging any human body, face, hand, pose, clip, held prop, outfit or concept image, load the `human-anatomy` skill and read the matching section of `_reference/ANATOMY_MISTAKES.md` (every anatomy fault already rejected, with pictures). Check full-size frames yourself against that file before calling it fixed. Every game with a human body stamps the shared checks (`python _tools/stamp_kit.py <Game> <Prefix> AnatomyQA`, wiring in `_shared/AnatomyQA/README.md`). Every new anatomy rejection adds a row and a before/after picture there.
- Every game gets a brand-new character with its own body, face, silhouette, outfit and colours. Never reuse or recolour one from another game.
- Use an artist-made, rigged model with a recorded licence. Never the Unreal mannequin, even dressed. The template mannequin is for skeleton and animation use only.
- Never model a face, head or body from code. Code-made meshes are for hard-surface props, buildings and terrain.
- Exactly one visible body per character. When a new body goes on, the old one is removed, never left animating underneath ("four hands").
- Living eyes: glossy eyeballs, a blink every 2 to 6 s, and a look toward whoever speaks or whatever the hero works on.
- The hero's colours stand out from the scene they spend most time in.
- Compare at least three candidate models close up at full size before choosing. Then compare the hero side by side with a character from a shipped game. If ours looks cheaper, it is not done.
- Look from every side after every change: face close-up, three-quarter front, side, back, straight above, the play camera, and 12 consecutive frames at 30 fps of each action. Make sure each shot really shows that side.
- Animals, robots and creatures get the same care: they move and sound like what they are.
- Human heroes (from the person's fourth game on): start from an artist-made body with a face, eyes and hair. Slim an over-muscular body to a natural shape. Clothes may be built as layers pushed out from the body's own surface, so they keep its weights and bend with it. Clothes are neat, themed and whole. Check hands, seams, straps and hair close up, and check sitting, pointing and carrying poses.
- Limbs never pass through the body or clothes, clothes never flicker, and an object is thrown or held from the hand, never from the chest.

### Animation (no Mixamo): follow `_reference/ANIMATION_PLAYBOOK.md`
- **Lock the base first:** the hero mesh passes the grade check (edge loops, smooth weights at joints) and the rig is locked (rest pose, facing, no scale keys, sign-safe quaternions) before any clip; a locked rig is never swapped mid-game.
- **Skeleton swap before retargeting (person's rule, 12 Dec; in test):** a new human character is put on the Mesh2Motion skeleton once, keeping its own mesh and weights, and the clips then play uncorrected; don't bend every clip to the character's old rig. Read `_reference/SKELETON_SWAP.md` first (proven in Blender, not yet in Unreal). Never swap a rig already locked in a game. Log each new result there.
- **Source ladder:** search the clip catalogue first (`python _tools/clip_catalog/clip_search.py "<action> <species>"`: Mesh2Motion 342 clips incl. horse/fox/bird/shark/dragon rigs, Quaternius UAL1+UAL2, KayKit, UE template, our asset libraries; `clip_extract.py <id> --game <Game>` copies it and writes the manifest) → retarget → small layered fix → hand-key only with the pasted "NO FIT" search result on the kanban card.
- **Two-round timebox:** a clip that fails two review rounds is replaced from a lower rung, never patched a third time.
- **Body rules on every clip:** joint limits (`_reference/JOINT_LIMITS.md`), no roll jump > 45°/frame, no body part inside another unless asked, held props >= 1 cm clear of the body and both arms, reach <= 90% with bent elbows, centre of mass over the feet, foot slide < 2 cm, wind-up/contact/follow-through/settle visible.
- **Range of motion on every 3D model that moves (the person's rule, 12 Dec), before any clip and after any change to mesh, armour, clothes or rig:** pose every moving joint (elbow, knee, shoulder, hip, wrist, ankle, neck, spine, fingers; on machines every hinge, wheel and arm) at rest, half and full range (`_reference/JOINT_LIMITS.md`), and look at each from front, side, back and top. It fails if the pivot is not at the joint's centre (over 1 cm off), a hard part covers or overruns the joint, a gap or tear opens, or a part passes through another. Each rigid piece (forearm guard, elbow cap, knee cap, shoulder pad) belongs to one side of its joint and stops short of it. Then measure every clip: wrist bend <= 70, wrist twist <= 35 (60 with a twist bone), elbow and knee one way only. Skip it only for models with no moving part.
- **Runtime code corrects at most 5 cm or 10° per bone;** a bigger fix goes in the clip. Additive clips play only as additive.
- **A check log with any warning is not verified.** Then eyes: front, side, play camera and a 12-frame strip, judged by you strictly.
- **Never Mixamo data** (watch by eye only, never download, retarget or copy keys; `clip_extract.py --check <file>` refuses Mixamo hashes); **never AI motion tools** (m2mr, prompt2rig, video-to-motion). Record every clip's source and licence truthfully in the manifest.
- **First-person hands, always:** every FP hand pose and held grip is made in FP Hand Studio (`fp-hand-posing` skill), or keyed inside the joint range of motion (`_reference/JOINT_LIMITS.md`) and then checked by the studio. Never type finger angles into a script by eye. Each pose passes `check_grip_contact`, never had a safety-gate REFUSED worked around, and every clip passes `_tools/twist_check.py`. Then judge full-size hand close-ups yourself. Full bodies go through Full Body Studio once built (`_reference/FULL_BODY_STUDIO_SPEC.md`).
- **Bad studio result = fix the studio:** a correct pose refused, a wrong pose passed, a squeeze that overshoots or a check that disagrees with the frame is a bug in `_tools/fp_hand_studio`. Reproduce it in a small headless script, fix the cause, bump the version and CHANGELOG, and re-run it. Never route around it with typed angles.
- **Your named tool is an order:** when the person names a tool or source (Mesh2Motion, a clip, FP Hand Studio), stop the current approach at once (no more key edits on the old clip), switch in the same turn and write `USER-NAMED: <tool> · switched <time>` on the card; going back needs proof that it can't work, and their yes.

## 3D asset quality and art direction (mandatory)
Read `_reference/rules/3D_ASSET_QUALITY.md` before modelling, importing or judging any character or model. Short form: match the game's style; build from a measured front/side/back turnaround; one fused skin; painted maps; living eyes; rebuild, don't patch, after two failed rounds; no AI-generated meshes.
Any model made by script (SDF, marching cubes, claymation) also follows `_reference/rules/SDF_CLAY_PIPELINE.md`. Short form:
- each part group is its own mesh, shown alone, then fitted together (never one blended field)
- realistic first, clay pass after
- lattice noise and colour for fine grain (sine noise stripes)
- vary repeated pieces
- check the hero's scale and clearance in game before polishing

## 3D character and clothing mesh rules (strict)
Read `_reference/rules/CLOTHING_MESH.md` (and the `game-clothes` skill) before making or changing outfits or held props. Short form: sleeves from the torso, clothes offset from the body mesh, hidden skin deleted, weights transferred, prop pivot at the grip.

## Movement, collision and hands
- Everything that looks solid is solid, for the hero, other characters, carried objects and the camera.
- Characters move with Unreal's character movement or a swept, collision-checked move. Setting a position every frame ignores collision, and it is the cause of most "walks through a chair" rejections. Teleports are only for respawns and scene cuts the camera does not show.
- Every prop a body can reach keeps its collision. Place props by tracing down onto the floor and checking against what is already placed. Every small prop has support under it.
- **No prop overlaps another, in any game.** Every placement path, whether spawned at runtime, generated, or placed by a content script, tests the new prop's bounds against every prop already placed (and walls, doors and play space) and moves or drops it on a hit. A prop resting on another (a box on a shelf) touches only at its base. A check runs in every autoplay and content pass and logs `QA-VIOLATION prop-overlap <A> <B>` when two props interpenetrate by more than 1 cm; one is a failed run. Visible clipping in a screenshot is a bug in the placement code, never a one-off nudge.
- Sitting or lying: stop the body at the nearest point it can stand, then move the mesh onto the furniture. Never walk the body into the seat.
- Two bodies standing at their marks are at least the sum of their radii plus 10 cm apart.
- Feet stay planted on the real ground: no sliding, sinking or floating. Tie leg motion to the distance really moved.
- Use real animation clips where a library has them, blended over 0.15 to 0.3 s, never snapping. Actions run in clear beats: reach, grip, do one thing, let go.
- **Arms never stretch when holding something.** A held item sits close enough that both elbows stay visibly bent. A hand target beyond 90% of the arm's full reach (shoulder to wrist) moves the item closer to the body; it never straightens the arm, and IK never stretches bones. Judge it from a full-size side view: a straight, locked arm on a carried item is a bug.
- Hands close around what they hold, the object is rigid in the hand, and nothing passes through fingers. A hand close to its grip can still look broken: judge hands from full-size side views, not from a distance check alone.
- A hand-over has both halves: the receiver reaches and grips before the object moves, both hands ride it across, then the giver lets go.
- Followers and rescued characters must be seen: run them beside or ahead of the hero, never behind the camera.
- Hazards and rules are real and visible: a hazard hurts every character every time, a "hide" prompt really hides, effects show their cause, and there is no hidden auto-aim. Rules live in the game, never only in the autoplay.
- Things that are destroyed break into debris. Tools are fetched, used and put back.

## Camera
- One steady third-person camera. No fancy swings, drifts or shakes. Cuts are one frame, never blends through walls.
- The camera never goes inside or through anything, and nothing blocks the view of the hero. Fix a blocked view by moving the camera, or, in games with walls and props inside the play space (rooms, dioramas, cluttered levels), with a soft occlusion fade on props only (boxes, placed props, trees; never walls, floors or the map's shell, which still block the camera): a dithered see-through hole around the camera-to-hero line that eases in and out over 0.25 s and never cuts the floor under the hero (`_reference/CAMERA_OCCLUSION_FADE.md`). Consider it for every new third-person game without being asked. Never hide or remove world objects outright, and never pop them out with a hard cut: reviewers call it weird.
- The whole hero stays in frame, with the feet about three quarters of the way down. To keep feet in frame, lower the boom pivot instead of pitching the camera at the floor.
- Nothing hangs or stands in the camera's path. Cut-scene and title cameras are placed in code from the subject's own position, and re-captured after any layout change.

## Controls and input: test like a player (user rule)
Code that compiles and an autoplay that wins do not prove the controls work. The person keeps finding "hero doesn't walk where I click" and "mouse sensitivity too low". On every new game and every fix round, test the controls through real key, mouse and gamepad input on the same path a player uses (never by calling the gameplay function directly), and fix what feels wrong before handing over.
- **Direction.** W/stick-up moves away from the camera, A/D strafe left/right on screen, the hero turns to face its move direction smoothly. Check after any camera change.
- **Click-to-move / click-to-aim.** The hero goes exactly where the cursor clicked (deproject the cursor, trace to the ground, path there). Click near, far, left, right, behind the hero, on a prop and on an unreachable spot: it walks to that point or the nearest reachable one, never the opposite way, never a stale earlier target. The cursor's hot spot matches the point used.
- **Mouse feel.** Default look sensitivity is the same in every game (person's rule, 12 Dec): 0.05° per mouse count at `Mouse speed` 1.00 (a 20 cm swipe at 800 dpi turns about 315°), measured through real input, never a number typed per game. `Mouse speed` is always a draggable slider with its number beside it (0.20 to 3.00), never buttons. Details: `_reference/rules/UI_RULES.md` ("Mouse sensitivity: the same in every game"). The slider and `Invert look` apply at once and persist. Zoom and scroll have sensible steps.
- **Buttons and menus.** Every button works by mouse click, keyboard (arrows/Enter/Esc) and gamepad; the click lands on the button as drawn (DPI/screen-map scale applied to hit boxes); hover, press and focus show; one click fires once. Esc opens/closes pause from play and goes back from sub-screens.
- **Input mode.** The cursor shows and works in menus, hides and is captured in play (or stays visible in click-to-move games); after pause, restart, title and alt-tab, input still works and no key stays stuck down.
- **Responsiveness.** An action starts within about 0.1 s of the press; no input is eaten during fades or call-outs except where the game shows why. Every on-screen prompt's key really does that action, and rebinding changes both.
- **How.** One short input check per game drives real input events through the PlayerController and logs `QA-VIOLATION input <action> expected <x> got <y>`; then one look at a real frame for each fix. This is focused, not an exhaustive suite: it covers every control a player touches, once.

## Look, world and lighting
- Bright beats dark. Daylight exposure EV100 8.5 to 11.5 with the sun from the side of the play area. Night and interiors EV100 2 to 3.5 with strong, warm fill light.
- Start exposure and shadows at their final values, so the first frames of the title do not jump or settle.
- Every surface carries handmade detail: blended layers, wear, dirt in corners, scatter. Materials read as what they are: water like water, wood like wood. Nothing blurry, stretched or plastic.
- Dress every scene generously: rich ground, plants, props, a background. Past the play area there is ground, horizon and sky, never a void. Views through windows and doors show a real scene.
- Everything is grounded and attached, and complete from every angle. No floating grass or fences, no hollow backs, no gaps round doors and windows.
- A living world: leaves sway, water has depth and clean edges, fire looks real. No pop-in as the camera moves.
- Nothing flickers: no two surfaces at the same depth (decals 0.5 to 1 cm off walls), no glossy flat boards under screen-space reflections, no light flicker over 5 cycles a second, no effect that fills the whole screen.
- **Depth fighting:** before building, exporting or placing any model, trim, decal, ground plane or FX plane, load the `depth-fighting` skill. Every exported mesh passes `_tools/zfight/zfight_check.py` (no same-facing faces under 2 cm apart in game, over 400 cm2), and every ground mark is a decal, never a flat plane.
- The hero is always easy to see: no glow that washes the scene out, no stray lights.

## Sound
Sound is reviewed as closely as the picture. Build it in layers and balance it.
- Music is a real, soft melody that fits the mood, never noise.
- Footsteps differ per surface and stay in sync with the feet. Every action has its own sound, with a strong sound at the start of each one.
- Small details: cloth, gear, breathing, room tone, ambience. Background loops stay quiet, fade with distance, drop indoors and stop on end screens.
- Animals and creatures sound real. No AI-generated voices: use subtitles with sound effects for speech.
- Hold loop audio components with strong pointers, or the engine frees them after a minute and the game goes silent.
- Target about -20 LUFS with no clipping and no silent gaps. Before review stop 2, search a run's log for one-shot sound events: a game with only its loops playing passes every test.

## Assets
Read `_reference/rules/ASSET_SOURCES.md` before sourcing anything (sources table, licences). Short form: CC0/CC-BY/MIT/OFL only; download by script into its own folder; reject anything whose non-AI origin can't be shown; make what's missing by script and keep the exported files; record every asset at once.
- **Save every Gemini image in the project** (the person's rule, 9 Dec: it becomes good content later): every image made with Gemini / `mf-bei` / MythicFrame for a game (concept art, mood frames, level and phase frames, prop sheets, turnarounds, UI mockups) is copied the moment it is made to `<Game>/Concept/<kind>/<name>_v<N>.jpg` (kinds: `hero`, `level`, `props`, `ui`, `mood`), and its prompt, date and account are added to `<Game>/Concept/prompts.md`. Never leave one only in `D:/GeminiWeb/mythicframe/outputs/` or Downloads. Ideas with no project yet go to `IdeaConcepts/`. These images are reference only: never in `Content/` or `asset-library/` (AI-made).

## Checks that fail a run
The game logs a `QA-VIOLATION` line with the frame and reason. A run passes only with zero, and with no log errors.
- A body or the camera inside a solid. The hero out of frame or cut by its edge for 0.3 s. The camera crushed against a wall.
- UI pieces overlapping, text on the hero for 0.4 s, text under 28 px, a readout that disagrees with the game state, a prompt whose key does nothing.
- A hand more than 10 cm from its grip, feet sliding, a limb jumping more than 25 cm in one frame, a turn in a single frame, a prop with nothing under it.
- Test styles, each of which must reach an ending: the good run, a bad run that ends worse, standing still, going the wrong way, real key and mouse input, and every ending.
- Run tests on a fixed time step and off-screen (`-RenderOffscreen -benchmark -fps=30`), so no window opens on the person's screen.
- Walk-into test: drive the hero and each other character straight at every object from several sides, and fail if one ends up inside or passes through.
- Film the whole run at 30 fps and run a flicker scan and a near-black scan on the film.
- After every run, search the log for `Ensure condition`, `Failed to compile` and `LoadErrors`.
- Run the full suite only when rules or movement changed. A UI-only fix needs the good run and the full autoplay.

Checks prove the game works. Only looking proves it is good.

## Critical moments review
Flaws in key moments reach reviewers even when every check passes, because nobody looked at the right frames at full size.
- Log the start and end time of every critical moment: each pick-up, hand-over, delivery, landing, story action, close-up and the ending.
- From the 30 fps film, pull every frame of each moment at full size, cropped to the action, from the play camera and from the side. Never thumbnails.
- Look at only those frames yourself, as a reviewer who has not seen the code or logs, and ask "list everything a strict reviewer would reject". Fix each point, re-film and ask again until it finds nothing.
- Every flaw found is fixed, not listed. A hidden hero or a mostly black frame is never minor, however short.

## Review stops
Exactly two per game. More than two and games get stuck in endless rounds.
- **Stop 1, after the proof scene:** `<Game>/Review/approval1/` holds supporting stills and notes (the hero in the real scene from every side and close up, one real interaction, the HUD, final lighting, views in every direction, and the idea's lines ticked off against the game); save the video to `D:\Videos\autoplay\<Game>_approval1_v<N>.mp4`.
- **Stop 2, before recording:** `<Game>/Review/approval2/` holds supporting stills and notes (what changed since stop 1: title, HUD in play, every prompt and card, pause, every story action in beats, every ending, every character's face, and 12-frame 30 fps strips of each move); save the autoplay video to `D:\Videos\autoplay\<Game>_approval2_v<N>.mp4`.
- The person reviews a video, not screenshots. Save every recorded autoplay or review video (review stops, quick-looks, `_tools/record_run.py`, `_tools/ue_qa.py film`, and agent-recorded runs) directly to `D:\Videos\autoplay\` with the game name and an incrementing version suffix (`_v1`, `_v2`, `_v3`, ...) in the filename (`D:\Videos\autoplay\<Game>_autoplay_v1.mp4`, `D:\Videos\autoplay\<Game>_approval1_v1.mp4`, `D:\Videos\autoplay\<Game>_approval2_v1.mp4`, `D:\Videos\autoplay\<Game>_overnight_v2.mp4`)—never inside `<Game>/Review/` or other project folders. Before saving, check `D:\Videos\autoplay\` for existing `<Game>_*` videos and increment the version (`_v<N+1>`) so runs never share the same name or overwrite previous recordings. Film from the play camera, with sound, at review quality: 720p, CRF 30, aiming under 50 MB (`ue_qa.py` film defaults). Only the person's submission video is 1080p. At stop 1 it is the proof scene, about 30 seconds with the hero moving and the one real interaction. At stop 2 it is a whole autoplay run from the title screen to the ending. This is a review video, not the submission video: the person still records that one themselves.
- **Quick-look videos are fast:** play the game in real time (autoplay), record its window, speed it up to about 1 minute, and save it to `D:\Videos\autoplay\<Game>_<label>_v<N>.mp4`. Done in minutes, never frame-by-frame. Frame-by-frame filming (`ue_qa.py film`) runs at about 1 frame a second, so a whole run takes hours: never use it for a quick look. Only the final review video may use it, and only when asked.
- Review captures stay small: screenshots and frame strips are 720p or a crop, saved as JPG (quality about 85), never 4K or PNG sequences. Delete a round's raw frames once its review is done. Captures are named for what they show. They are for your own checks. Run the critical moments review before each stop, so the person only sees what already passed fresh eyes.
- Then stop. Tell them the video is ready, where it is, how to watch it (full screen, start to end, pausing on anything that looks off) and what to reply (the time in the video and what looks wrong).
- Turn their reply into a fix list of at most the 8 worst flaws, only ones that would fail review. Each names the moment in the video, the source file and line, the wrong value and what fixed looks like. No new features in a fix round.

## Recording
Read `_reference/rules/RECORDING.md` when preparing the person's shot list or checking their recording (1 to 2 min, 1080p H.264, sound on, no cursor or editor panels).

## Package
Read `_reference/rules/PACKAGE.md` in full before building any submission ZIP. Never package from memory: the asset-library audit and post-zip checks there are mandatory. Upload order: 1st `asset-library.zip`, 2nd `<Game>.zip`.

## Feedback rounds
Read `_reference/rules/FEEDBACK_ROUNDS.md` when the person pastes moderator feedback. Short form: the named points are examples; review the whole video, fix every similar flaw, fix causes not symptoms, re-film and re-review everything downstream.

## Traps that cost whole rounds
- glTF imports turn Nanite on. With Nanite off in the project, the engine draws a crude fallback. Switch Nanite off on every imported mesh and compare the triangle count with the source.
- A glTF model's +X often lands on Unreal's +Y. Measure the bounding box before placing parts.
- Re-importing a skeletal mesh resets its materials to grey. Re-run the material step after every import and look at one frame before reading any log.
- A grey checker after a new material means it failed to compile. Search the log for `Failed to compile`.
- Quaternius rigs carry a 100x-scaled armature and a rest pose that is not the bind pose. Fold the scale into mesh, skeleton and clips and key every joint, or limbs fly.
- Museum scans have dead, flat eyes and sometimes pins or tags. Replace the eyes with glossy ones and hide every pin.
- Unreal is left-handed. Before any hand work, shoot the hero from straight above and check the right hand goes to a target on the right.
- Looks-only randomness (blinks, leaves, crowds) uses its own random stream, or it shifts gameplay between runs.
- Never name a GameMode method `StartPlay`. Never call `SetCursorPos`. In editor Python, `unreal.Color` takes keywords (`r=, g=, b=, a=`).
- The first shot of a capture run comes out half-built: start every shot list with a throwaway shot.
- Small printed textures (signs, labels) are set never-stream, or a capture shows them blurred.
- **SourceArt / Asset-Library Disconnect:** Generating UI or fonts into `SourceArt/` and importing straight into Unreal leaves `.uasset` files in `Content/` with no raw source in `asset-library.zip`. Reviewers run an automated diff between `Content/` and `asset-library.zip` and reject immediately. Always save raw assets directly into `asset-library/`.
- **Asset library omissions reject submissions:** Unreal Engine stores `AssetImportData` for every asset. If materials import from `_downloads/textures/` or characters use nested folders/`.tga` files or fonts (`Cinzel`, `Inter`) stay only in `Content/`, failing to mirror them into `asset-library/` triggers instant automated audit failure. Always audit `AssetImportData` before packaging.

## Housekeeping
- **Keep the games folder root clean:** test scripts, logs and scratch output never go in `D:\UnrealProjects\` itself. They go in `<Game>/_work/` (or the session's scratchpad), and shared ZIPs go in `_share/`.
- Unreal projects, captures and test films fill a drive fast. After a game is submitted, remove its `Intermediate`, `DerivedDataCache`, test-unzip folders, old builds and recording frames. Never remove `Content`, `Source` or the asset library.
- Git never holds videos (`.mp4`, `.mov`, `.mkv`, `.webm`, `.avi`), profiles (`.utrace`) or chronicle files (`.chronicle/`): every game's `.gitignore` lists them.
- **Lane worktrees are temporary.** Each one carries its own build (about 1.5 GB). The moment a lane is merged and its tree is clean, remove it (`git worktree remove <path>`, then `git worktree prune`), and start the next round's lanes fresh. At most 6 worktrees per game exist at once. Before ending a merge round, `git worktree list` shows only lanes still working. The person once found 48 old worktrees using 77 GB.
- **Disposal (finished games off D:):** the keywords `dispose <Game>` (dry run), `dispose <Game> apply`, `dispose <Game> force`, `restore <Game>` follow `_reference/DISPOSAL.md` with `_tools/disposal.py`. First remind the person to commit and push on GitHub; the script refuses unless committed and pushed, or the person typed `force`.
- **Games ledger** (`_reference/GAMES_LEDGER.md`, `python _tools/games_ledger.py`): before building any system, model, VFX or sound, run `games_ledger.py find "<words>"` and reuse what an accepted game already has. Code is mirrored in `_library/Reuse/<Game>/`; when a file is on an unplugged drive, ask the person to connect that drive (the tool names it) instead of rebuilding it. When the console status changes, run `games_ledger.py set <Game> status accepted|rejected|submitted`.
- **Picking ideas**: `start_ideas.bat` opens `ideas.html` (scores all pool ideas against our games, Archive for taken ideas, one-click concept images). Rebuild with `python _tools/idea_picker.py build [--pool <new json>]` after a new pool or a status change.
- A game moves to `AcceptedGames/` only when the person says the console shows Accepted. Its code becomes a reference for technique, never for look.
- Save every prompt and fix list the person sends in `<Game>/_prompts/`.

## Lessons learned
After each game or feedback round, add a lesson here only if it is general and fits on one line, written as a check that can fail ("text on the hero for 0.4 s is a violation"), not as a wish ("keep the HUD clean"). Long stories go in `_reference/` and are searched only when that problem comes up.
- Start every new game from `_reference/SocksAndSuspects_retro/KICKOFF_CHECKLIST.md`. That game took 3 days and 158 tickets; most of the time went on process, videos and redoing the hero, the camera and the combat rules.
- No gameplay code before the person has picked the hero model from three renders. Stand-in offsets broke the cap, the wrap and the hop on the real mesh.
- Anything attached to a character hangs off a named bone, sized from the measured mesh bounds. A typed offset on a stand-in pivot is a bug.
- Main menu to game, pause, loss and win menus, and restart all work in the first playable build. The person found "main menu not connected" themselves.
- Never more than 3 lanes. Tracking is the kanban only, unless the person asks for more.
- UI was rejected as too big or overlapping in BarrowSun, FeatherDaedalusKept and SocksAndSuspects. A play UI piece outside its screen-map zone or over its size limit is a `QA-VIOLATION`, and the busy-frame screenshot is checked at every review stop.
- Kickoff with concept art: first one hero turnaround (front, side, back, plain background) in the game's style, then measure it and build only that hero to the full bar (mesh, maps, rig, idle). Seven characters built at once from a sphere kit cost 10 review rounds and were all rejected.
- A model that still reads as primitives after two rounds is rebuilt from its turnaround; fur, tufts and lashes never fix a bad silhouette.
- Soft or furry characters are sculpted as one signed-distance field (smooth-min blends, carved sockets, marching cubes), never voxel-unioned separate meshes; cheeks that read as separate balls fail. Method: `_reference/CHARACTER_SCULPT_TECHNIQUE.md`.
- Fur that reads as a painted texture fails: furry heroes get combed shell fur (16 shells, strand alpha mask), and anything worn on fur sits above the fur length.
- A character's design numbers live in one module that the sculpt, painter and rig all read; a threshold typed in one script and not the others is a bug.
- Every texture imported from `_downloads/textures/`, every character texture subfolder (Skeleton, Golem), every `.tga` skin map, and every raw font file (`Cinzel`, `Inter`) must exist in `asset-library/` before packaging. Missing import sources are an instant rejection.
- In UE 5.8 editor Python, setting `material_interface` on `static_materials`/`materials` struct copies does not stick (slots stay WorldGridMaterial): use `StaticMesh.set_material(i, m)`, or build new `SkeletalMaterial` structs, and read the slots back.
- A fixed exposure (EV100 8.5 to 11.5) needs physical light values: sun about 5000 to 8000 lux, and emissive and fog-inscattering colours scaled by about 500; a 10 lux sun at EV 9.5 renders the scene black.
- A static mesh imported without collision never stops a physics body: give every simulated prop a primitive (box or sphere) as its physics root and check that it comes to rest in the log.
- A file from Mixamo (or retargeted from one) anywhere in `Content/` or `asset-library/` fails the package audit: animation is hand-keyed by us, Mixamo is watched only by eye.
- An IK hand target beyond the arm's reach leaves the hand off what it holds without any error: log every frame's wrist-to-target miss; over 10 mm on a held prop is a bug, fixed by moving the prop's path into reach, never the hand alone.
- A hand that holds anything (grip, rod, cartridge, tool) has its finger curls keyed for that grip: five fingers, natural joint bends, closed on the object, none fused, missing, doubled, twisted or floating; a base clip's open fingers on a new prop is a bug (checked close up from the eye and the side).
- A sky that turns black or shows engine warning text: read `_reference/SKY_DOME_ERROR_TEXT.md` first (a `//` mid-line in a Custom HLSL node, `is_sky` off, or a shot taken before shaders finished compiling).
- Every animated character plays its clips through the C++ cross-fade player in `_reference/AnimCrossfade/` (0.25 to 0.35 s blends, `NoteMove` before any component jump, step-down height held then dropped); a `->PlayAnimation(` call on a character outside that player's fallback is a bug, because it snaps poses (DeckOfDrownedStreets, 25 Nov).
- A control that works only in code is a bug: on every game and fix round, real input (keys, mouse clicks, gamepad) moves the hero the way pressed or clicked, mouse speed feels right, and every button responds; the person kept finding these themselves.
- A sculpt from marching cubes must have a positive signed volume before any bake, snap, clearance push or inside/outside test: inward faces silently bake normal maps pointing into the body (blue channel near 0) and push straps inside it.
- Two same-facing faces under 2 cm apart (in game cm) z-fight from the play camera: `_tools/zfight/zfight_check.py` on the exported mesh must report none over 400 cm2 (the FatesMiddleManager bell roof ribs sat 0.6 cm off the slope).
- Dead C++ asset lookups behind `Exists()` or a fallback branch still fail Parsewave review: never leave `*Assets::Exists(...)`, `FPackageName::DoesPackageExist(...)`, `LoadObject`, or `/Game/...` string literals in `Source/` pointing to an asset missing from `Content/` (e.g. `SM_MothWing` in `Lanternwake`). Either ship the asset in `Content/` + `asset-library/` or remove the lookup from C++.
- Every exported character clip passes `_tools/twist_check.py --rest <skinned rig>` (TWIST-OK) before review: forearm twist over 20° (45° with twist bones) wrings the elbow into a spiral; palms turn from the shoulder and wrist (SkimmingForTheSpring, 5 Dec).
- Hero collision radius < measured mesh half-width at the widest pose of every clip (jump, fall, land, climb, actions; arms, feet, held items; +2 cm), a reach that exceeds it without a wall check, or any reachable prop with no pawn-blocking collider, is a bug: walk and jump the hero into a wall and each small prop from the side, playing each action there, and check the frames (ChalklineClimb arm in wall, walk-through tents, 6 Dec).
- Thin or fine detail shimmers from the play camera (bar codes, small print, railings, grilles, wires): every stroke in a printed texture is at least 1/40 of the print's width, thin parts are at least 2 screen px wide at play distance and spaced at least their own width apart, and a 2 s still hold of each dressed area passes `_tools/shimmer/shimmer_scan.py` before the person records (ChalklineClimb label, balcony railings, 6 Dec).
- A Custom HLSL node that reads `.a` from a VertexColor RGB pin fails to compile and the whole mesh silently renders in the default material (plain white, no checker): pass alpha as its own input, decode FBX vertex colours with pow(C, 2.2), and grep every run log for `Failed to compile Material` (PatchTheColossus, 7 Dec).
- A script-made character meshed as one smooth-blended field melts its parts together (hair into beanie, scarf into chin): every part group is its own mesh (PatchTheColossus keeper, 7 Dec).
- Geometry noise finer than 3x the marching-cubes step, or sum-of-sine noise at fine scale, draws diagonal stripes: fine grain goes in colour with lattice noise (PatchTheColossus chest, 7 Dec).
- A sky light whose `bRealTimeCapture` is set after it registers captures one black sky and adds no fill (brown shadows, sepia scene): set mobility and real-time capture in the constructor and check one frame with the sun off (PatchTheColossus, 7 Dec).
- A Try again / Retry after a loss that lands on the title screen, or restarts before the last checkpoint reached, is a bug: carry `bSkipTitle` + `CheckpointIndex` on the GameInstance through the level reopen and spawn at that checkpoint (several games, 7 Dec).
- A Try again or Restart that shows any title element (menu, logo, title camera) for even one frame is a bug: the long first frame after `OpenLevel` fades menus fully in, so HUD and controller treat a pending `bSkipTitle` start as play and the run starts on the GameMode's first Tick (`_reference/rules/UI_RULES.md`, ProbationaryHuman, 7 Dec).
- Text that touches or overlaps its frame, button or panel edge, or is squeezed below about 55% of its size, is a bug in every game: each framed text keeps a clear gap inside the art's inner face (at least 6 px), the HUD runs a margin guard that logs `UI-VIOLATION text-margin <piece>`, and a run at 1080p and 720p must log none before handover; never a ScaleBox on text that changes while its panel is collapsed (it keeps a stale scale) (PummelRealms prompt slots, 10 Dec).
- First-person fingers posed by typed angles, or a studio refusal or false pass worked around instead of fixed in `_tools/fp_hand_studio`, is a bug: the FangsInFourFour baton grip came out broken, then flat (box-based gate, hold passing with straight fingers; fixed in 2.0.9, 7 Dec).
