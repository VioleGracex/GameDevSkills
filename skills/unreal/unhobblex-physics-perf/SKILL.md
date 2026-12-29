---
name: unhobblex-physics-perf
description: "Physics hitches: debris, cloth, fluid and sleeping bodies (Unreal, Unity)."
---

# UnhobbleX Physics & Frame-Pacing Patterns (Unreal 5.9 & Unity 6)

Distilled from **UnhobbleX** (`https://github.com/villevu/UnhobbleX`, MIT — multithreaded CPU PhysX 2.x patcher + standalone physics playground). Use this skill when physics, debris, cloth, glass shards, fluid/particles, or raycast queries cause frame-time spikes, jitter, or CPU bottlenecks.

> **Scope & legacy contract note:**
> - **Unreal (`D:\UnrealProjects`)**: New projects use **UE 5.9** (`D:/Unreal/UE_5.9`, Chaos Physics) with no Parsewave contract. Only the 6 games in `D:\UnrealProjects\_reference\parsewave\games.txt` stay on UE 5.8 + contract rules. Never run white-box physics audits inside a black-box `/parsewave-review` video-only session.
> - **Unity (`D:\UnityProjects`)**: Mostly **Unity 6** (`6000.3–6000.7`, PhysX 5 / Jobs / Burst), no contract rules.
> - Heavy builds, benchmarks, and headless captures must still go through `python D:/UnrealProjects/_tools/heavy_lock.py --game <Project> -- <command>`.

---

## 1. Core Principles from UnhobbleX

| Pattern (UnhobbleX source) | What to Apply |
| --- | --- |
| **Multithreaded fan-out** (`par_*.c`, `ux_fluid_schedule.h`, `playground/independent/parallel.h`) | Batch homogeneous dynamic work onto worker threads using read-only snapshots + separate write buffers. Avoid per-frame heap allocations, lock contention, or spinning workers. |
| **Aggressive sleep & hysteresis** (`mafia_debris_sleep.cpp`, `me_shard_sleep.h`) | Lower active cost of settled debris/shards with explicit linear + angular sleep thresholds and a settle counter. Wake only on real impulse/overlap above epsilon so resting piles cost ~0 ms and never jitter. |
| **Hard budgets & pooling** (`me_particle_budget_impl.h`, `bl2_adaptive_goo.h`) | Cap live debris/shards/particles/cloth instances strictly. Pre-warm and recycle via a ring-buffer pool (oldest settled item recycled first) instead of spawn-and-destroy per hit. |
| **Query caching** (`mafia_query_cache.h`) | Cache static raycasts/line-traces/overlaps when origin, direction, and distance change less than a small epsilon and world geometry revision is unchanged. |
| **Adaptive update rate** (`settled_liquid.h`, `mafia_update_policy.h`) | Throttle secondary sims (far cloth, settled fluid/goo, background debris) by distance, visibility, and kinetic energy. Keep hero/gameplay collision at full fixed rate. |
| **Stability & clamping** (`me_glass_impl.h`, `me_cloth_policy.h`) | Clamp max linear/angular velocity and impulse per step to prevent explosive depenetration. Keep collision geometry simple (capsules/boxes/convex hulls) and never mix raw render meshes into dynamic piles. |
| **Per-stage timing buckets** (`par_prof.c`, `par_overlay_dxgi.c`) | Measure **broadphase, solver, cloth, particles/debris, and queries** separately from **Present/VSync wait**. Averages hide spikes — always inspect p95/p99 and hitch frames. |

---

## 2. Unreal Engine 5.9 (Chaos Physics)

- **Threading:** Keep `UObject` mutations on the Game Thread. Move pure math / spatial filtering / batch scoring to `UE::Tasks::Launch` or `ParallelFor` (avoid raw `std::thread` or busy-wait loops).
- **Fixed / Async Physics:** For heavy dynamic scenes, evaluate Chaos Async Physics Tick with fixed timestep rather than variable `Tick` delta spikes.
- **Debris & Sleeping:**
  - Pre-warm debris/shard pools at load (`SPAWNING.md`), park when settled, cap live count.
  - Set conservative Chaos sleep thresholds and angular/linear damping on small shards; never let falling debris overlap into spawning geometry.
  - Remember `D:\UnrealProjects` frame-pacing invariants: **`t.MaxFPS=60`**, `FrameRateLimit=60.000000`, `r.VSync=1`, `bUseVSync=True`, motion blur off. Do **not** uncap FPS to mask physics hitches.
- **Profiling & Verification:**
  - Run `python D:/UnrealProjects/_tools/hitch_check.py` before blaming hardware.
  - For UE 5.9 vs 5.8 engine audits or isolated FBX physics/rig import checks, use `unreal-skills/scripts/unreal_audit.py` and `unreal_proof.py`.
  - Keep `editor_ready.py build <Game>` passing `READY` after any C++ change.

---

## 3. Unity 6 (PhysX 5, Jobs & Burst)

- **Threading:** Offload custom cloth/particle/debris/spatial-hash updates to C# Job System + Burst (`IJobParallelFor` with `NativeArray`/`NativeList` persistent allocators). Zero per-frame GC allocations (`LINQ`, `new List`, boxing).
- **PhysX Tuning:**
  - Drive movement via `CharacterController` / `Rigidbody` sweeps (never `transform.position` teleport through walls). Set `Rigidbody.interpolation = RigidbodyInterpolation.Interpolate` on bodies the camera follows.
  - Use `Physics.simulationMode = SimulationMode.FixedUpdate` (or explicit `Script` step when orchestrating custom pre-step Jobs). Keep Layer Collision Matrix tight to minimize broadphase pairs.
  - Use `Physics.RaycastNonAlloc` / `OverlapSphereNonAlloc` with pre-allocated buffers instead of allocating array variants.
- **Sleeping & Pooling:**
  - Tune `Physics.sleepThreshold` and per-body `sleepThreshold` / `linearDamping` / `angularDamping` for debris shards; recycle oldest settled pieces from a pre-warmed pool.
  - Never uncap framerate: keep `QualitySettings.vSyncCount` and `Application.targetFrameRate = 60` per `D:\UnityProjects\CLAUDE.md`.
- **Verification:**
  - Close the Editor before running batchmode or `python D:/UnityProjects/_tools/world_check/world_check.py both <Project> --scene <Scene>`.
  - Compare A/B frame captures with `gameplay-visual-review/scripts/compare_runs.py` (300 warmup + 1,000 measured frames).

---

## 4. Optional Advisory Hook (`scripts/physics_hook.py`)

`scripts/physics_hook.py` is a pure-stdlib, fast (`<20 ms`), **non-blocking** advisory hook for Claude Code `UserPromptSubmit` / `PostToolUse` (`Edit|Write`):
- Only emits a one-line reminder when a prompt or edited file touches physics, Chaos, PhysX, debris, cloth, fluid, ragdoll, particle budgets, or raycast queries.
- Automatically detects `D:\UnrealProjects` vs `D:\UnityProjects` and notes legacy Parsewave contract status if the active project is listed in `D:\UnrealProjects\_reference\parsewave\games.txt`.
- Always exits `0` and never blocks edits or interferes with `recording_hold.py`, `kanban_guard.py`, `anatomy_gate.py`, `v1_gate.py`, or `editor_ready.py`.

## Full description (for search)
Apply multithreaded CPU physics, aggressive sleeping, debris/particle budgeting, query caching, cloth/fluid stabilization, and per-stage profiling patterns distilled from villevu/UnhobbleX — adapted for Unreal Engine 5.9 (Chaos, UE::Tasks) and Unity 6 (PhysX 5, Jobs/Burst). Use when fixing physics hitches, debris/cloth/fluid lag, high raycast cost, or jittering piles.
