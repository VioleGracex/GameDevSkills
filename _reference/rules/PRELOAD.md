# Preload everything before play: the general no-lag strategy (every game; person's rule, 15 Dec)

**The problem:** the game freezes for a moment the first time an effect plays, an enemy appears or a sound plays. ConcourseRepo, DeadboltMotel, Springblade and TwinDepthLance all had it.

**The cause:** each of these "first times" makes Unreal do slow work in the middle of a frame:
- read a file from disk,
- create and register an actor,
- compile a GPU pipeline (PSO) for a material on a new kind of mesh,
- or clean up garbage left by things that were destroyed.

**The rule:** nothing is loaded, created, compiled or drawn for the first time during play. Everything is done once behind the title, kept alive, and reused from a pool.

Proven on two games on 15 Dec:
| Game | Before | After |
|---|---|---|
| DeadboltMotel | first silver shot 156 ms, first hound from a rift 71 ms, guest runs out 62 ms | all gone |
| Springblade | 50-70 ms garbage-collection pause every minute, first-hit stalls | no stall over 150 ms after the title |

The cost is a title that loads 1 to 2 s longer.

## Scope (person's rule, 18 Dec)
Every VFX, every UI screen (pause, end cards, story cards, settings), every heavy animation (montages, attacks, death, get-up), every enemy and every material is warmed once on the main menu, or behind a moment the player cannot feel (fade to black, a door, a cut-scene, a loading card). Opening the first safe, meeting the first enemy or the first win screen must not hitch. Any frame over 50 ms in play is a `QA-VIOLATION hitch <what>`.

## The five layers (do all five, in this order)

### 1. Load every asset before the title shows
A `LoadObject` the first time something is used is a disk read in the middle of a fight. Sounds are the most common offender. ConcourseRepo's `Sfx` helper loads each sound by name the first time it plays.
- In the GameInstance `Init` (or the GameMode's `InitGame`), load **the game's whole content folder**, not a hand-written list. Hand lists always miss something: DeadboltMotel's list missed the creature skins.
  ```cpp
  IAssetRegistry& Reg = FModuleManager::LoadModuleChecked<FAssetRegistryModule>("AssetRegistry").Get();
  TArray<FAssetData> Found; Reg.ScanPathsSynchronous({ TEXT("/Game/<GP>") });
  Reg.GetAssetsByPath(FName("/Game/<GP>"), Found, /*recursive*/ true);
  for (const FAssetData& A : Found) {
      const FString P = A.PackagePath.ToString();
      if (P.Contains("/Maps") || P.Contains("/Rig") || P.Contains("/M2M")) continue;   // levels and editor-only sources
      if (UObject* O = A.GetAsset()) { Warm.Add(O); if (USoundBase* S = Cast<USoundBase>(O)) UGameplayStatics::PrimeSound(S); }
  }
  // UPROPERTY() TArray<TObjectPtr<UObject>> Warm;  on the GameInstance, so GC never drops and reloads them
  ```
- Also load the engine assets you use (for example `/Engine/BasicShapes/Sphere`).
- Every name lookup helper (`Sfx("Clang")`, `Mesh("SM_X")`, material by name) reads from a cache filled here. A cache miss during play logs `QA-VIOLATION late-load <name>`.
- Log the result: `[<GP>] preloaded N assets (M sounds) in X s`.

### 2. Pool everything that appears more than once
Spawning and destroying actors in a fight costs a create/register spike, and garbage-collection pauses later.
- Enemies, projectiles, corks/bullets, debris, decals, effect actors and pickups are created during load. Then they are **parked**: hidden, no collision, no tick, at a spot off the map.
- When one is used, it is fully reset: transform, velocity, health, timers, material parameters, particle state, audio.
- Park it again instead of destroying it. Keep a cap on how many are alive (`SPAWNING.md`).
- **A parked actor must cost nothing.** Switch off the actor tick, the component ticks and movement. Set the skeletal mesh to `OnlyTickPoseWhenRendered`. In Springblade, 20 hidden guards still evaluated a full pose every frame.

### 3. Draw each look once behind the title (the warm-up shelf)
This is the GPU half, and it is usually the "lag the first time I see that VFX". The first time a material is drawn on a new kind of primitive (static mesh, skeletal mesh, instanced mesh, Niagara sprite or ribbon, decal, translucent, with or without a light), Unreal may have to compile its pipeline state (PSO).
- UE 5.8 PSO precaching (`r.PSOPrecaching=1`, on by default) starts that compile when a component is **registered**. So anything registered during load is covered. Anything first registered mid-fight compiles mid-fight, and so does anything made at runtime (procedural meshes, dynamic material combos).
- During the title:
  1. Spawn one of every effect kind, one of every enemy kind, and every gate, portal and pickup, at about 1/100 of their size, just in front of the title camera and hidden behind a title UI element.
  2. Turn their lights to 0 and their audio to silent, and let them draw for 0.5 to 1 s.
  3. Park them (or destroy them once; this is before play).
- Draw every game material once on a tiny plane or decal the same way, as DeadboltMotel's `WarmDraw` does for everything under `/Game/<GP>/`.
- Optional, for packaged builds only, if a check still shows PSO hitches: a bundled PSO cache (a `-logPSO` run, then `ShaderPipelineCache` in the package). Test a "first launch on a new PC" with `-clearPSODriverCache`.
- If a short splash is needed to hide the shelf, use a 0.5 to 1 s themed splash before the title, never a black screen (Springblade: a 0.6 s paper splash).

### 4. Keep garbage collection out of play
- After layers 1 to 3, nothing is created during play, so GC has little to do. Set it to run rarely and in small steps, in `Config/DefaultEngine.ini`:
  ```ini
  [/Script/Engine.GarbageCollectionSettings]
  gc.AllowIncrementalReachability=True
  gc.IncrementalReachabilityTimeLimit=0.002
  gc.AllowIncrementalGather=True
  gc.IncrementalGatherTimeLimit=0.002
  gc.TimeBetweenPurgingPendingKillObjects=600
  ```
  These are Springblade's exact lines. They removed its 50-70 ms pause every 61 s.
- Run one full GC on purpose behind the title, after the warm-up shelf (`GEngine->ForceGarbageCollection(true)`), and on restart behind the fade.

### 5. Measure, never guess
- Build: `editor_ready.py build` runs `_tools/perf_hitch/hitch_check.py lint`. It catches late `LoadObject`, spawn-and-destroy, global hitstop and scaling collision in a tick.
- Run: one normal play (not an autoplay suite) with `-ExecCmds="stat dumphitches"`, then read it with `python _tools/perf_hitch/hitch_check.py log <log>`. It must show no stall over 150 ms after the title, and none over 60 ms at the first shot, the first enemy, the first effect of each kind and the boss.
- Read the hitch log before blaming the machine.

## Pitfalls already paid for
- **Slower arrivals break wake rules.** In Springblade, the hero outran a guard that was still being lowered in, so it never woke and the hall could not be cleared. After pooling, check every enemy still wakes and comes for the hero.
- **The shelf showing on the title:** lights, eye glows and fire loops must be off, and the shelf hidden behind UI. DeadboltMotel's scarecrow fire sound played on the title until it was silenced.
- **The warm list in the wrong place:** a `TArray<UObject*>` without `UPROPERTY` is not a GC root, so the assets reload later.
- **Hand-written folder lists:** load the whole `/Game/<GP>` tree and exclude only editor-only folders.

## Checklist for a game (about 1 to 2 hours)
1. Find every `LoadObject` or name lookup outside load: `grep -n "LoadObject\|FindObject\|StaticLoad" Source/` and route each through the cache filled in layer 1.
2. Find every `SpawnActor` or `Destroy()` called during play and put each behind a pool (layer 2). Check parked actors don't tick.
3. Add the warm-up shelf (layer 3) for every effect kind, enemy kind and gameplay actor.
4. Add the GC lines (layer 4).
5. Build READY, then one play with `stat dumphitches` and `hitch_check.py log`. Report the before and after stall table.

Reference code: DeadboltMotel `DMGameInstance::PreloadAll`, `ADMGameMode::WarmDraw` and `TickWarm` (commit c93794b); Springblade `Docs/loading_plan.md` (commit 79f6513).

## Sources
- Epic, PSO precaching: https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine
- Epic tech blog, shader stuttering: https://www.unrealengine.com/en-US/tech-blog/game-engines-and-shader-stuttering-unreal-engines-solution-to-the-problem
- Epic, bundled PSO caches: https://dev.epicgames.com/documentation/en-us/unreal-engine/manually-creating-bundled-pso-caches-in-unreal-engine
- Epic, Niagara scalability and best practices (pooling): https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-and-best-practices-for-niagara
- Forum, first Niagara activation drop solved by a PSO cache: https://forums.unrealengine.com/t/niagara-component-how-to-avoid-fps-drop-for-first-time-activation/274096
