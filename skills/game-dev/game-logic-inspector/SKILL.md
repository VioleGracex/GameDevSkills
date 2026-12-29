---
name: game-logic-inspector
description: "Study how an installed PC game works, without changing it."
---

# Game Logic Inspector

A safe, strictly read-only inspection and reverse-engineering skill designed for game developers and designers who want to learn how commercial games achieve specific gameplay mechanics, camera systems, time dilation/slow-motion, combat sequences, and AI behavior.

## Core Mandates & PC Safety Guarantees

1. **Zero-Touch / Strict Read-Only**: NEVER modify, patch, replace, or write into the original game directories, executables, paks, or saves.
2. **PC & System Protection**: Never install intrusive kernel drivers, dangerous system hooks, or unverified executables. All extraction and inspection is non-invasive and isolated.
3. **Dedicated Analysis Scratchpad**: All generated dumps, manifests, deconstructed schemas, and logs must be stored in isolated analysis directories (e.g. `E:\game-analysis\<game>` or `scratch/`), never in the game folder.
4. **Purpose**: Educational and technical deconstruction for game development inspiration, clean-room reimplementation, and architecture design in Unreal Engine, Unity, or Godot.

---

## Technical Deconstruction Workflow

### 1. Engine & Asset Reconnaissance
- Fingerprint the engine version, project name, shipping executable, and asset container types using `um scan "<game-path>"` or manual manifest inspection.
- Inspect engine manifests (e.g., `Manifest_UFSFiles_Win64.txt` in Unreal Engine) to discover exact naming conventions, class hierarchies, and blueprint/actor classifications without unpacking gigabytes of data.

### 2. Subsystem Identification

| Gameplay Subsystem | Unreal Engine Signatures | Unity Signatures |
| :--- | :--- | :--- |
| **Camera & Transitions** | `CameraManager`, `CameraConfig`, `DynamicCameraPath`, `CameraShake`, `LookAtComponent` | `CinemachineBrain`, `VirtualCamera`, `CameraTargetGroup`, `ImpulseSource` |
| **Time Dilation / SlowMo** | `CustomTimeDilation`, `GlobalTimeDilation`, `Slomo`, `CurveFloat` modulation | `Time.timeScale`, `Time.fixedDeltaTime`, Coroutine / DOTween interpolation |
| **Combat & Turn Logic** | `BattleManager`, `BattleTransition`, `TurnSequence`, `EngagementType`, `Formation` | `TurnStateMachine`, `CombatCoordinator`, `EncounterTrigger`, `ActionQueue` |
| **Animation Choreography** | `AnimMontage`, `AnimInstance`, `RootMotion`, `LookAtIK`, `EpicBattleSequenceActor` | `PlayableGraph`, `Timeline`, `AnimatorController`, `AnimationRigging` |

### 3. Logic Extraction & Reverse Engineering (Safe Tools)
- **Manifest & String Extraction**: Grep and parse UFS manifests, string tables, and reflection names to determine class hierarchies and enum values.
- **Data Schemas & Assets**: Inspect Data Tables (`DT_*`), Data Assets (`DA_*`), and Structs (`S_*`, `F*`) using non-destructive inspection tools (e.g., FModel in read-only mode, UAssetGUI, ILSpy for .NET/C#).
- **Reflection & Disassembly**: If needed, read public symbols or exported names in shipping binaries to map out execution flow and state transitions.

### 4. Re-architecting for Own Games
Translate the extracted game logic into clean, production-ready code or blueprints:
- **Architecture Flowcharts**: Mermaid diagrams of state machines and sequencing.
- **Math & Spatial Formulas**: Camera framing angles, distance calculations, field-of-view (FOV) transitions, target weighting.
- **Implementation Templates**: Clean C++, C# (Unity), or Blueprint nodes ready to drop into personal projects.

## Full description (for search)
Non-destructive game logic analysis and reverse-engineering skill for game developers. Safely inspects PC game installations (Unreal Engine, Unity, Godot, custom engines) to deconstruct cameras, time dilation/slow-motion, combat state machines, AI, and animations for inspiration and design studies in your own games without modifying game files or risking system instability.
