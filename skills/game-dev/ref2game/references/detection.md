# Engine Detection & Project Context Awareness

The `ref2game` skill is designed to run directly inside an existing game project folder. It automatically determines whether the project uses **Unity** or **Unreal Engine**, or prompts the user if ambiguous.

---

## 1. Detection Heuristics

When the skill is invoked, run `scripts/detect_engine.py` (or check directory signatures directly from the workspace root):

### Unity Engine Signature
A project is confirmed as **Unity** if either of the following matches:
1. `ProjectSettings/ProjectVersion.txt` exists.
   - Reading `m_EditorVersion:` yields the exact Unity version (e.g. `6000.0.23f1`, `2022.3.18f1`).
2. `Assets/` directory exists AND `Packages/manifest.json` exists.
   - Checking `manifest.json` identifies installed packages:
     - `com.unity.render-pipelines.universal` → **URP (Universal Render Pipeline)**
     - `com.unity.render-pipelines.high-definition` → **HDRP**
     - `com.unity.inputsystem` → **New Input System**
     - `com.unity.cinemachine` → **Cinemachine**
     - `com.unity.2d.animation` → **2D Animation / Skeletal Skinning**
     - `com.unity.2d.tilemap` → **2D Tilemap**

### Unreal Engine Signature
A project is confirmed as **Unreal Engine** if either of the following matches:
1. Any `*.uproject` file is present in the workspace root or parent directory.
   - Reading `EngineAssociation` yields the UE version (e.g., `"5.3"`, `"5.4"`, `"5.5"`).
   - Inspecting `Plugins` lists active plugins (e.g. `Paper2D`, `PaperZD`, `EnhancedInput`).
2. `Config/DefaultEngine.ini` exists AND `Content/` directory exists.
   - Presence of `Source/` indicates a C++ project; absence indicates a Blueprint-only project.

---

## 2. Precedence and User Overrides

1. **Explicit User Declaration**:
   If the user states "in Unity" or "for Unreal" in their prompt, or provides `--engine unity` / `--engine unreal`, **immediately use the specified engine** regardless of folder contents.
2. **Auto-Detection**:
   If the project directory matches Unity or Unreal, announce the detected engine and project details in the first progress message:
   ```text
   Detected Unity 6 project (URP, New Input System). Scaffolding in Assets/Ref2Game/...
   ```
3. **Ambiguity / Fresh Directory**:
   If neither engine signature is detected (e.g. the user invoked the skill in an empty scratch directory), prompt the user with a single multiple-choice question:
   - Option 1 (Recommended): **Unity Engine** (Creates `Assets/Ref2Game/` with C# systems, URP/2D pipelines)
   - Option 2: **Unreal Engine 5** (Creates `Content/Ref2Game/` with Blueprints, Paper2D/PaperZD or 3D)

---

## 3. Unity MCP Server Detection

If Unity is detected, check if the `unity` MCP server tools are available in the current session (e.g., `mcp_unity_editor_status`, `capture_game_view`, `editor_play`):
- **If Unity MCP is connected**:
  - The skill can directly create GameObjects, attach components, load scenes, enter Play mode, and capture live in-engine screenshots for the Fidelity Critic!
- **If Unity MCP is not connected**:
  - The skill generates pristine, production-ready C# scripts, assets, sprites, and companion `.meta` files directly into `Assets/Ref2Game/`. When the user switches to the Unity Editor, Unity auto-compiles and imports everything instantly.
