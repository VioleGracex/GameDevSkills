# Game development skills

Skills for making games with Unreal, Unity and Blender. They work in Claude Code, Antigravity and Gemini CLI.

Some skills are by other authors: a `LICENSE` file or an author named inside a skill is theirs, and their terms apply.

## Install
```
python install.py claude antigravity gemini --project D:/MyGame
```
Name only the programs you use. Add `--groups game-dev unreal` (or `unity`, `blender`) for engine skills, `--only <skill> <skill>` for a few, `--global` instead of `--project` for every project. Fewer skills work better: each program has limited room for the list.

| Program | In a project | For every project |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |

A skill you changed yourself is never overwritten. `--check` tests what is installed. The reminder hooks (`hooks/` in some skills) are for Claude Code only.

Skills that run a script in `_tools/` or `_shared/` still need those folders from the games PC.

## Update
Run `python sync.py`, then commit and push.

## game-dev (69)

| Skill | What it does |
|---|---|
| [anatomy-check](skills/game-dev/anatomy-check/SKILL.md) | Ultimate anatomy check: every check in ONE run with one report and fix list: rings, colour sheets, clipping, range of motion, twist, clip limits, flicker, hand grip. Run on any finished or changed 3D character, clip or grip. Also a Blender panel. |
| [human-anatomy](skills/game-dev/human-anatomy/SKILL.md) | Anatomy check for 3D bodies: verify a character, hand, pose, animation clip, outfit or concept image. Load before making or judging any, or saying "fixed". Tools: colour sheets, ring check (squashed limbs), range of motion. First-person hands: fp-hand-posing. |
| [human-anatomy-2d](skills/game-dev/human-anatomy-2d/SKILL.md) | Anatomy check for 2D characters: sprites, sheets, GIFs, chibi, portraits, Spine, pixel art. Load before making or judging any. Draws a red-pen fix list. |
| [fp-hand-posing](skills/game-dev/fp-hand-posing/SKILL.md) | Hands and grips (FP Hand Studio): pose first-person hands or any character holding an item, then check contact and clipping. |
| [fp-video-report](skills/game-dev/fp-video-report/SKILL.md) | Make a step-by-step MP4 of a first-person hand grip from its Blender file. |
| [machines-and-buildings](skills/game-dev/machines-and-buildings/SKILL.md) | Robots, machines, buildings and stairs: joints, pistons, gears and tracks that never look disconnected; what is one mesh, which wall runs longer, no flicker at joins. Load before modelling or rigging any of them. |
| [combat-feel](skills/game-dev/combat-feel/SKILL.md) | Combat you can read, with no clipping: attack warnings, block, parry, dodge, roll, dash; long weapons, spears, arms and jumps that never go through walls or enemies. Load before making or judging any fight or attack clip. |
| [game-clothes](skills/game-dev/game-clothes/SKILL.md) | Clothes, boots, armour, uniforms, hats, wigs for rigged characters: what is one mesh, a separate part, a normal map or nodes. Load before making or fixing any. |
| [skeleton-swap](skills/game-dev/skeleton-swap/SKILL.md) | Rig a new human or retarget clips: choose the skeleton once. Also for twisted arms or broken wrists after a retarget. |
| [paired-move](skills/game-dev/paired-move/SKILL.md) | Two bodies or a body and an object moving together: hand over, open, pull, sit, grab, takedown, dock. Also for shaky or drifting interactions. |
| [gait-color-check](skills/game-dev/gait-color-check/SKILL.md) | Check a 2D walk or run cycle: sliding feet, stiff or wrong leg order, bounce. |
| [world-logic](skills/game-dev/world-logic/SKILL.md) | Level check for 3D: do buildings, stairs, doors, lights and props make sense, and are they reachable and held up? Load before laying out, dressing or judging a level. Fills v1 gate WD-11. |
| [world-logic-2d](skills/game-dev/world-logic-2d/SKILL.md) | Level check for 2D: backgrounds, tilemaps, parallax, isometric and board maps. Load before drawing or judging one. |
| [ground-check](skills/game-dev/ground-check/SKILL.md) | Props planted in the ground: floating, sunk, tilted or clipping plants, poles, rocks, stalls; dropped weapons and corpses. Load before placing props or writing drop and death code. |
| [nav-check](skills/game-dev/nav-check/SKILL.md) | Bots and enemies walking: stuck, bunched up, lost, and ways out of the map. Load before writing how they move and after any layout change. |
| [depth-fighting](skills/game-dev/depth-fighting/SKILL.md) | Flicker and z-fighting: surfaces at one depth, strobing outlines, cloth clipping. Load before building or placing models, decals or ground planes. |
| [evidence-shots](skills/game-dev/evidence-shots/SKILL.md) | Proof screenshots: which frame, camera spot and lens show a fault. Load before any check picture or saying "fixed". |
| [video-review](skills/game-dev/video-review/SKILL.md) | Review a gameplay video the person sends: find faults, stutter and lag, then fix them. |
| [video-edit](skills/game-dev/video-edit/SKILL.md) | Edit a recording for upload: compress, rename, cut, speed up. Never reviews the game. |
| [game-work](skills/game-dev/game-work/SKILL.md) | Work on one game from its kanban: /game-work <Game>. |
| [lane-coordinator](skills/game-dev/lane-coordinator/SKILL.md) | Lanes and the heavy queue: long waits, slow PC, "how long will this take". Load before queueing more than one heavy job. |
| [skill-finder](skills/game-dev/skill-finder/SKILL.md) | Find the right skill: search all installed skills by plain words, check they load, open the skills page. Use when unsure which skill fits, or when asked "which skill", "where is the skill for". |
| [game-wiki](skills/game-dev/game-wiki/SKILL.md) | Game wiki, codex, GDD or lore site: make one or add characters, levels, story and art. |
| [ui-iteration-hub](skills/game-dev/ui-iteration-hub/SKILL.md) | UI hub: one page with every UI concept, mockup and screenshot of a game. Use whenever UI pictures are made or reviewed. |
| [mf-bei](skills/game-dev/mf-bei/SKILL.md) | Make images with Gemini or ChatGPT in the browser (MythicFrame, no API key). The default for concept art. |
| [mf-gen](skills/game-dev/mf-gen/SKILL.md) | Make an image with whichever MythicFrame engine is ready. |
| [mf-animate](skills/game-dev/mf-animate/SKILL.md) | Turn an image into a short looping GIF. |
| [mf-gif](skills/game-dev/mf-gif/SKILL.md) | Make an animated GIF. |
| [mf-design](skills/game-dev/mf-design/SKILL.md) | Poster, logo or UI mockup image. |
| [mf-restyle](skills/game-dev/mf-restyle/SKILL.md) | Restyle a picture: same subject, new art style. |
| [mf-visualize](skills/game-dev/mf-visualize/SKILL.md) | Explanatory, diagram-style picture. |
| [mf-prompts](skills/game-dev/mf-prompts/SKILL.md) | Special prompts: clothes, pose, map grid, frame, props, art styles. |
| [ask-bei](skills/game-dev/ask-bei/SKILL.md) | Ask Gemini, ChatGPT or Suno through the open browser. |
| [fal-ai-generation](skills/game-dev/fal-ai-generation/SKILL.md) | fal.ai images, video, audio, 3D (paid). |
| [higgsfield-workflow](skills/game-dev/higgsfield-workflow/SKILL.md) | Higgsfield media tools and models. |
| [image-reference-workflow](skills/game-dev/image-reference-workflow/SKILL.md) | Explore concepts and edit accepted reference images. |
| [character-sheet-pipeline](skills/game-dev/character-sheet-pipeline/SKILL.md) | Front character sheet and parts for 3D modelling. |
| [prompt-master](skills/game-dev/prompt-master/SKILL.md) | Write or fix a prompt for another AI tool, only when asked. |
| [perfect-cutout](skills/game-dev/perfect-cutout/SKILL.md) | Remove a flat green, blue or magenta background cleanly. |
| [cutout-edge-healing](skills/game-dev/cutout-edge-healing/SKILL.md) | Repair cut-out edges: fringe, halos, broken outlines. |
| [codixel](skills/game-dev/codixel/SKILL.md) | Pixel art from a reference image, step by step. |
| [animate-2d](skills/game-dev/animate-2d/SKILL.md) | Rig and animate a 2D character with bones (idle, walk, attack, 360 turn), or make a painted background move, for Spine, Unity or web. Also for stiff or floaty clips, or "not like the GIF". |
| [chibi-spine-animator](skills/game-dev/chibi-spine-animator/SKILL.md) | Full-body chibi in Spine: rig, idle, walk, attack. |
| [spine-anime-animator](skills/game-dev/spine-anime-animator/SKILL.md) | Anime portrait in Spine 3.8: eyes, hair, breathing, live wallpaper. |
| [layered-2d-idle-animator](skills/game-dev/layered-2d-idle-animator/SKILL.md) | Looping idle from one 2D illustration (layers, WebP). |
| [fetch-9slice](skills/game-dev/fetch-9slice/SKILL.md) | Buttons, panels, frames, bars and icons as 9-slice PNG. |
| [ref2assets](skills/game-dev/ref2assets/SKILL.md) | One reference picture into a full 2D and UI asset pack. |
| [ref2game](skills/game-dev/ref2game/SKILL.md) | One reference picture into a playable game slice. |
| [game-ui-craft](skills/game-dev/game-ui-craft/SKILL.md) | UI guide: margins, spacing, theme, icons before words, HUD, menus. Load before any game UI. |
| [game-ui-workflow](skills/game-dev/game-ui-workflow/SKILL.md) | Build a game's HUD, menus and icons from an approved concept. |
| [web-to-ugui](skills/game-dev/web-to-ugui/SKILL.md) | Web UI design into Unity UGUI prefabs. |
| [game-animation-integration](skills/game-dev/game-animation-integration/SKILL.md) | Wire approved clips into movement and combat. |
| [game-audio-workflow](skills/game-dev/game-audio-workflow/SKILL.md) | Game sound bank: voices, foley, impacts, UI, ambience. |
| [game-level-design](skills/game-dev/game-level-design/SKILL.md) | Plan a level layout, encounters or terrain. |
| [game-logic-inspector](skills/game-dev/game-logic-inspector/SKILL.md) | Study how an installed PC game works, without changing it. |
| [game-vfx-workflow](skills/game-dev/game-vfx-workflow/SKILL.md) | Game effects from reference to engine. |
| [gameplay-visual-review](skills/game-dev/gameplay-visual-review/SKILL.md) | Check a visual change in the running game. |
| [motion-reference-workflow](skills/game-dev/motion-reference-workflow/SKILL.md) | Pick motion references or transfer approved motion. |
| [3d-production-routing](skills/game-dev/3d-production-routing/SKILL.md) | Which 3D workflow to use for a model, material, clip or effect. |
| [materials-to-game](skills/game-dev/materials-to-game/SKILL.md) | Material maps, and baking a high-poly model to a game mesh. |
| [img2threejs](skills/game-dev/img2threejs/SKILL.md) | Picture into a Three.js model in code. |
| [video-watch](skills/game-dev/video-watch/SKILL.md) | Look through a video as frames and timestamps, for motion reference. |
| [workspace-authoring](skills/game-dev/workspace-authoring/SKILL.md) | Workspace cards, report tabs and Markdown reports. |
| [game-design-check](skills/game-dev/game-design-check/SKILL.md) | Game design check: is it fun, a new idea, one rule or mechanic, a small prototype test, boss and enemy fights, economy and upgrades, first minutes, control feel, camera for the genre. Load before building a new game's core or when play feels dull. |
| [game-story](skills/game-dev/game-story/SKILL.md) | Game story: write or check scenes, dialogue, choices, quests and endings; find plot holes and people who know too much. |
| [game-translate](skills/game-dev/game-translate/SKILL.md) | Translate a game: text IDs, placeholders, subtitles, Arabic and right-to-left, fonts with missing letters. Has a checker script. |
| [game-online](skills/game-dev/game-online/SKILL.md) | Multiplayer and accounts: co-op, host or server, lobby, rejoin, host leaves, login, cloud saves, cheating. Load before network code. |
| [game-release](skills/game-dev/game-release/SKILL.md) | Release a game: market check, Steam, Google Play and itch page, capsule sizes, trailer, build check, purchases, ads, publisher offer. |
| [horror-game-design](skills/game-dev/horror-game-design/SKILL.md) | Make a horror game scary: dread, sound, jump scares, tension curve, gore and age rating, hiding among people. With the 10-page horror research PDF. |

## unreal (54)

| Skill | What it does |
|---|---|
| [ue-game-asset-plan](skills/unreal/ue-game-asset-plan/SKILL.md) | Start of a new Unreal game: plan which assets it needs before fetching or building any. |
| [ue-asset-sources](skills/unreal/ue-asset-sources/SKILL.md) | Where to get models, textures, sounds, music, fonts, with licences. |
| [ue-asset-modifier](skills/unreal/ue-asset-modifier/SKILL.md) | Change library assets to fit the game: colours, weathering, shape, style, triangle budget. |
| [ue-characters-and-assets](skills/unreal/ue-characters-and-assets/SKILL.md) | Make premium characters, animals and props for Unreal by script. |
| [ue-character-locomotion](skills/unreal/ue-character-locomotion/SKILL.md) | How characters and animals move: foot lock, stride speed, climbing, four legs. |
| [ue-lighting-and-cinematics](skills/unreal/ue-lighting-and-cinematics/SKILL.md) | Lighting, exposure, grade and cinematic cameras in Unreal, with real numbers. |
| [ue-visual-quality](skills/unreal/ue-visual-quality/SKILL.md) | Visual quality bar and stills-film-fix loop for Unreal games. |
| [ue-game-setup](skills/unreal/ue-game-setup/SKILL.md) | Set up a PC or new Unreal C++ project; build, run or film that won't start. |
| [ue-game-tools](skills/unreal/ue-game-tools/SKILL.md) | Index of the ue-tool-* skills: which tool fixes which fault. |
| [ue-tool-coacd](skills/unreal/ue-tool-coacd/SKILL.md) | Collision that matches concave props (CoACD, UCX hulls). |
| [ue-tool-control-rig-grips](skills/unreal/ue-tool-control-rig-grips/SKILL.md) | Control Rig hand grips in Unreal: hold, carry, pass, pour, press. |
| [ue-tool-frame-exact-filming](skills/unreal/ue-tool-frame-exact-filming/SKILL.md) | Film gameplay with no skipped or repeated frames. |
| [ue-tool-instant-meshes](skills/unreal/ue-tool-instant-meshes/SKILL.md) | Remesh heavy models to clean low-poly and bake colour. |
| [ue-tool-material-maker](skills/unreal/ue-tool-material-maker/SKILL.md) | Procedural PBR surfaces with Material Maker. |
| [ue-tool-physics-control](skills/unreal/ue-tool-physics-control/SKILL.md) | Characters reacting to hits and pushes while animating (Physics Control). |
| [ue-tool-rigify](skills/unreal/ue-tool-rigify/SKILL.md) | Rig a generated or scanned humanoid with Rigify for Unreal. |
| [ue-tool-surge-xt](skills/unreal/ue-tool-surge-xt/SKILL.md) | Synthesised game sounds, loudness and click checks (Surge XT). |
| [ue-tool-unreal-insights](skills/unreal/ue-tool-unreal-insights/SKILL.md) | Low fps: find what a frame costs with Unreal Insights. |
| [ue5-pcg-building](skills/unreal/ue5-pcg-building/SKILL.md) | Modular buildings with PCG and Shape Grammar. |
| [unhobblex-physics-perf](skills/unreal/unhobblex-physics-perf/SKILL.md) | Physics hitches: debris, cloth, fluid and sleeping bodies (Unreal, Unity). |
| [ue-akil-character-movement](skills/unreal/ue-akil-character-movement/SKILL.md) | Copy of ue-character-movement with our folder's rules on top. |
| [ue-akil-procedural-generation](skills/unreal/ue-akil-procedural-generation/SKILL.md) | Copy of ue-procedural-generation with our folder's rules on top. |
| [ue-actor-component-architecture](skills/unreal/ue-actor-component-architecture/SKILL.md) | Actors and components: spawn, BeginPlay, attach, tick, pooling, interfaces. |
| [ue-ai-navigation](skills/unreal/ue-ai-navigation/SKILL.md) | Enemy AI: AIController, behavior tree, blackboard, perception, navmesh, EQS, Smart Objects. |
| [ue-animation-system](skills/unreal/ue-animation-system/SKILL.md) | AnimInstance, montages, notifies, blend spaces, state machines, root motion. |
| [ue-async-threading](skills/unreal/ue-async-threading/SKILL.md) | Threads, tasks, ParallelFor, timers. |
| [ue-audio-system](skills/unreal/ue-audio-system/SKILL.md) | Play and mix sound: AudioComponent, MetaSound, attenuation, music. |
| [ue-blueprint-cpp-interop](skills/unreal/ue-blueprint-cpp-interop/SKILL.md) | Expose C++ to Blueprint and back: BlueprintCallable, NativeEvent. |
| [ue-character-movement](skills/unreal/ue-character-movement/SKILL.md) | CharacterMovementComponent: jump, crouch, custom modes, slopes, moving platforms. |
| [ue-cpp-foundations](skills/unreal/ue-cpp-foundations/SKILL.md) | UCLASS, UPROPERTY, pointers, TArray, delegates, FName, FString, subsystems. |
| [ue-data-assets-tables](skills/unreal/ue-data-assets-tables/SKILL.md) | Data assets, data tables, soft references, async loading. |
| [ue-editor-tools](skills/unreal/ue-editor-tools/SKILL.md) | Extend the editor: details panels, menus, editor widgets. |
| [ue-game-features](skills/unreal/ue-game-features/SKILL.md) | Game Feature plugins and modular gameplay. |
| [ue-gameplay-abilities](skills/unreal/ue-gameplay-abilities/SKILL.md) | Gameplay Ability System (GAS): abilities, effects, attributes, cues. |
| [ue-gameplay-cameras](skills/unreal/ue-gameplay-cameras/SKILL.md) | Cameras: spring arm, first person, view blends, shakes. |
| [ue-gameplay-framework](skills/unreal/ue-gameplay-framework/SKILL.md) | GameMode, GameState, PlayerController, Pawn, respawn, damage, travel. |
| [ue-gameplay-tags-messaging](skills/unreal/ue-gameplay-tags-messaging/SKILL.md) | Gameplay Tags and event messages. |
| [ue-input-system](skills/unreal/ue-input-system/SKILL.md) | Enhanced Input: keys, gamepad, mapping, rebinding. |
| [ue-mass-entity](skills/unreal/ue-mass-entity/SKILL.md) | Mass Entity: huge crowds of agents. |
| [ue-materials-rendering](skills/unreal/ue-materials-rendering/SKILL.md) | Materials, render targets, post process, decals, Lumen, Nanite from C++. |
| [ue-module-build-system](skills/unreal/ue-module-build-system/SKILL.md) | Build.cs, plugins, LNK2019, C1083 and other build errors. |
| [ue-mover](skills/unreal/ue-mover/SKILL.md) | Mover plugin movement and rollback. |
| [ue-networking-replication](skills/unreal/ue-networking-replication/SKILL.md) | Multiplayer: replication, RPCs, OnRep, relevancy. |
| [ue-niagara-effects](skills/unreal/ue-niagara-effects/SKILL.md) | Niagara VFX from C++. |
| [ue-physics-collision](skills/unreal/ue-physics-collision/SKILL.md) | Collision channels, traces, sweeps, overlaps, rigid bodies. |
| [ue-procedural-generation](skills/unreal/ue-procedural-generation/SKILL.md) | Procedural worlds: PCG graphs, runtime mesh, instancing, noise. |
| [ue-project-context](skills/unreal/ue-project-context/SKILL.md) | Write or refresh the project context file the ue-* skills read. |
| [ue-sequencer-cinematics](skills/unreal/ue-sequencer-cinematics/SKILL.md) | Cutscenes: Level Sequences, camera moments, Movie Render. |
| [ue-serialization-savegames](skills/unreal/ue-serialization-savegames/SKILL.md) | Save games, versions, serialization. |
| [ue-state-trees](skills/unreal/ue-state-trees/SKILL.md) | StateTree logic and AI. |
| [ue-testing-debugging](skills/unreal/ue-testing-debugging/SKILL.md) | Automation tests, logs, asserts, crash debugging. |
| [ue-ui-umg-slate](skills/unreal/ue-ui-umg-slate/SKILL.md) | UMG, Slate, CommonUI, focus and input modes. |
| [ue-world-level-streaming](skills/unreal/ue-world-level-streaming/SKILL.md) | World Partition, level streaming, travel. |
| [ue-settings-and-power](skills/unreal/ue-settings-and-power/SKILL.md) | Settings menus and optimization: sliders that do nothing, sound too quiet, 60 fps that is not smooth, high power use. |

## unity (23)

| Skill | What it does |
|---|---|
| [unity-patterns](skills/unity/unity-patterns/SKILL.md) | Unity patterns: pooling, UniTask, ScriptableObjects. |
| [unity-skills](skills/unity/unity-skills/SKILL.md) | List, install, update or remove Unity skills for Antigravity. |
| [unity-android-build](skills/unity/unity-android-build/SKILL.md) | Build and test Unity for Android. |
| [ai-gamedev-workflows](skills/unity/ai-gamedev-workflows/SKILL.md) | AI game-making runbooks and scripts (Blender, Unity). |
| [asset-approval-review](skills/unity/asset-approval-review/SKILL.md) | Before and after page for approving assets. |
| [web-to-ugui-approval](skills/unity/web-to-ugui-approval/SKILL.md) | Web-to-UGUI with approval steps. |
| [web-ui-to-unity](skills/unity/web-ui-to-unity/SKILL.md) | Copy a web screen into a Unity prefab element by element. |
| [frame-performance](skills/unity/frame-performance/SKILL.md) | Low fps: compare two performance recordings, CPU or GPU spikes, p95 and p99. Reads reports only. |
| [graphics-triage](skills/unity/graphics-triage/SKILL.md) | Wrong shaders, reflections, shadows, HDR, GPU crashes: which graphics check to run. |
| [unity-inspect](skills/unity/unity-inspect/SKILL.md) | Read-only check of a Unity project: packages, scenes, upgrade, Safe Mode, endless errors. |
| [depth-fighting](skills/unity/depth-fighting/SKILL.md) | Flicker and z-fighting: surfaces at one depth, strobing outlines, cloth clipping. Load before building or placing models, decals or ground planes. |
| [evidence-shots](skills/unity/evidence-shots/SKILL.md) | Proof screenshots: which frame, camera spot and lens show a fault. Load before any check picture or saying "fixed". |
| [fetch-9slice](skills/unity/fetch-9slice/SKILL.md) | Buttons, panels, frames, bars and icons as 9-slice PNG. |
| [fp-hand-posing](skills/unity/fp-hand-posing/SKILL.md) | Hands and grips (FP Hand Studio): pose first-person hands or any character holding an item, then check contact and clipping. |
| [game-clothes](skills/unity/game-clothes/SKILL.md) | Clothes, boots, armour, uniforms, hats, wigs for rigged characters: what is one mesh, a separate part, a normal map or nodes. Load before making or fixing any. |
| [game-ui-workflow](skills/unity/game-ui-workflow/SKILL.md) | Build a game's HUD, menus and icons from an approved concept. |
| [ground-check](skills/unity/ground-check/SKILL.md) | Props planted in the ground: floating, sunk, tilted or clipping plants, poles, rocks, stalls; dropped weapons and corpses. Load before placing props or writing drop and death code. |
| [lane-coordinator](skills/unity/lane-coordinator/SKILL.md) | Lanes and the heavy queue: long waits, slow PC, "how long will this take". Load before queueing more than one heavy job. |
| [nav-check](skills/unity/nav-check/SKILL.md) | Bots and enemies walking: stuck, bunched up, lost, and ways out of the map. Load before writing how they move and after any layout change. |
| [skeleton-swap](skills/unity/skeleton-swap/SKILL.md) | Rig a new human or retarget clips: choose the skeleton once. Also for twisted arms or broken wrists after a retarget. |
| [video-edit](skills/unity/video-edit/SKILL.md) | Edit a recording for upload: compress, rename, cut, speed up. Never reviews the game. |
| [video-review](skills/unity/video-review/SKILL.md) | Review a gameplay video the person sends: find faults, stutter and lag, then fix them. |
| [web-to-ugui](skills/unity/web-to-ugui/SKILL.md) | Web UI design into Unity UGUI prefabs. |

## blender (29)

| Skill | What it does |
|---|---|
| [blender-core](skills/blender/blender-core/SKILL.md) | Start here for any Blender or bpy task. |
| [blender-addon-development](skills/blender/blender-addon-development/SKILL.md) | Write a Blender add-on. |
| [blender-animation](skills/blender/blender-animation/SKILL.md) | Keyframes, actions, NLA, retargeting, root motion. |
| [blender-asset-qa](skills/blender/blender-asset-qa/SKILL.md) | Check a mesh: normals, z-fighting, loose parts, UVs, weights. |
| [blender-character-rigging](skills/blender/blender-character-rigging/SKILL.md) | Armatures, Rigify, skin weights. |
| [blender-clothing](skills/blender/blender-clothing/SKILL.md) | Garments, weight transfer, cloth drape. |
| [blender-environment-kits](skills/blender/blender-environment-kits/SKILL.md) | Terrain, scatter, modular kits. |
| [blender-export-pipelines](skills/blender/blender-export-pipelines/SKILL.md) | Export to Unreal, Unity, Roblox, Godot, web. |
| [blender-facial-shapekeys](skills/blender/blender-facial-shapekeys/SKILL.md) | Faces: ARKit shapes, lip-sync, expressions. |
| [blender-game-animation](skills/blender/blender-game-animation/SKILL.md) | Rig and animate a supplied character for a game. |
| [blender-game-optimization](skills/blender/blender-game-optimization/SKILL.md) | LODs, triangle budgets, atlases, collision. |
| [blender-geometry-nodes](skills/blender/blender-geometry-nodes/SKILL.md) | Geometry Nodes. |
| [blender-hair-grooming](skills/blender/blender-hair-grooming/SKILL.md) | Hair, fur, beards, hair cards. |
| [blender-hardsurface-modeling](skills/blender/blender-hardsurface-modeling/SKILL.md) | Weapons, vehicles, machines, props. |
| [blender-lighting-lookdev](skills/blender/blender-lighting-lookdev/SKILL.md) | Lights, HDRI, turntables. |
| [blender-pbr-materials](skills/blender/blender-pbr-materials/SKILL.md) | PBR materials and map setup. |
| [blender-pipeline-automation](skills/blender/blender-pipeline-automation/SKILL.md) | Batch and headless jobs. |
| [blender-rendering](skills/blender/blender-rendering/SKILL.md) | Cycles and EEVEE renders. |
| [blender-retopology-uv](skills/blender/blender-retopology-uv/SKILL.md) | Retopology and UVs. |
| [blender-scene-setup](skills/blender/blender-scene-setup/SKILL.md) | Units, names, collections, libraries. |
| [blender-sculpting](skills/blender/blender-sculpting/SKILL.md) | Sculpting and remesh. |
| [blender-simulation](skills/blender/blender-simulation/SKILL.md) | Rigid bodies, cloth, fluid, smoke. |
| [blender-stylized-npr](skills/blender/blender-stylized-npr/SKILL.md) | Toon, cel, anime faces, outlines. |
| [blender-texture-baking](skills/blender/blender-texture-baking/SKILL.md) | Bake normal, AO and colour maps. |
| [blender-texturing](skills/blender/blender-texturing/SKILL.md) | Wear, dirt, decals, trim sheets. |
| [blender-time-of-day](skills/blender/blender-time-of-day/SKILL.md) | Sky, sunset, night, fog, god rays. |
| [blender-video-editing](skills/blender/blender-video-editing/SKILL.md) | Cut video, motion tracking. |
| [blender-weather-fx](skills/blender/blender-weather-fx/SKILL.md) | Rain, snow, storm, puddles. |
| [blender-workflow-recipes](skills/blender/blender-workflow-recipes/SKILL.md) | End-to-end recipes joining the blender-* skills. |
