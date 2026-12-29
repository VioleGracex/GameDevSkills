---
name: unity-skills
description: "List, install, update or remove Unity skills for Antigravity."
---

# Unity Skills Management

This skill allows the agent to inspect, list, install, and uninstall Unity AI skills across Global (`~/.gemini/config/skills/`) and Workspace (`.agents/skills/`) roots.

## Available Official Unity Skills
- `ui`: UI system router (routes to UI Toolkit, uGUI, or IMGUI)
- `ui-ugui`: Canvas hierarchies, RectTransforms, Layout Groups, UI prefabs
- `ui-uitk`: UI Toolkit (UXML, USS flex layouts, runtime binding)
- `ui-imgui`: Immediate Mode GUI for EditorWindows, Inspectors, PropertyDrawers
- `unity-cli`: Drive live Unity Editor via CLI, project management, editor installs
- `unity-package-management`: Headless/CI UPM package management
- `urp-postprocessing`: URP Volume framework effects (Bloom, Vignette, etc.)
- `validate-urp-render-graph-renderer-feature`: Unity 6+ URP Render Graph pass validation
- `shader-graph-create-custom-node`: HLSL reflection functions for Shader Graph
- `initialize-ai-navigation`: NavMesh, NavMeshSurface, NavMeshAgent, Obstacles
- `physics-3d-collision`: 3D physics collision matrix & layer setup
- `sprite-editor`: Sprite slicing, 9-slice borders, pivots, atlas generation
- `setup-multiplayer-services`: Unity Multiplayer Services (Matchmaker, Lobby, Relay)
- `setup-vivox-voice-chat`: Vivox 3D spatial voice, push-to-talk, channels
- `implement-in-app-purchases`: Unity IAP catalogs and receipt validation
- `levelplay-unity-integration`: LevelPlay / ironSource ad mediation
- `localization`: String tables, Asset tables, Locale switching
- `new-unity-project`: Project creation & scaffolding flow
- `build-live-game`: Standalone & mobile build workflows
- `optimize-audio`: Audio import settings, DSP buffer tuning
- `optimize-text-mesh-pro`: TMP dynamic fallbacks, SDF quality, atlas sizing
- `optimize-web`: WebGL / WebGPU build size and memory footprint

## Operations

### 1. List Installed Skills
Inspect directories:
- Global: `Get-ChildItem "$env:USERPROFILE\.gemini\config\skills"`
- Workspace: `Get-ChildItem ".\.agents\skills"`

### 2. Install a Skill to Current Project
Copy from plugin or global to `.agents/skills/<skill-name>`:
```powershell
Copy-Item "$env:USERPROFILE\.gemini\config\plugins\unity-skills\skills\<skill-name>" ".\.agents\skills\<skill-name>" -Recurse -Force
```

### 3. Uninstall a Skill from Current Project
Remove from `.agents/skills/<skill-name>`:
```powershell
Remove-Item ".\.agents\skills\<skill-name>" -Recurse -Force
```

### 4. Install / Uninstall Globally
- Add: Copy to `$env:USERPROFILE\.gemini\config\skills\<skill-name>`
- Remove: Remove from `$env:USERPROFILE\.gemini\config\skills\<skill-name>`

## Full description (for search)
Manage, view, install, uninstall, update, and search Unity skills for Antigravity AI agents. Use when the user asks to see installed Unity skills, install a new Unity skill, uninstall or remove a Unity skill, or sync skills between projects.
