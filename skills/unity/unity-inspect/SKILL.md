---
name: unity-inspect
description: "Read-only check of a Unity project: packages, scenes, upgrade, Safe Mode, endless errors."
---

# Unity inspection

Read the selected project's AGENTS.md and applicable rules. Require an explicit project path. Never derive the game root from this plugin's installation directory. Keep game rules, engine versions, scene names and Git publication rules in the project profile.

Run the bundled Python 3.11+ standard-library tool (replace `<plugin-root>` with this plugin's actual directory):

```text
python -B "<plugin-root>/tools/unity_scan.py" --project "<project>" --format markdown
python -B "<plugin-root>/tools/unity_scan.py" --project "<project>" --asset-root Assets/_Game --scene Assets/_Game/Scenes/Example.unity --format json
```

`--scene` and `--asset-root` are repeatable, must exist inside Assets or embedded Packages, and are optional. Pick only the task's relevant scopes. Default inventory lists assets by filename and reads known project configuration; it does not read arbitrary game configuration or credentials. No Editor, network, import, package install, tests or build is started. Results go to stdout. If saving evidence, redirect to an explicit report directory outside the game. Exit status: 0 no selected failure level; 1 findings at `--fail-on error|warning`; 2 invalid input. `--fail-on never` preserves findings while returning 0.

Report versions from ProjectVersion and manifest/lock separately; an SDK declaration does not prove installation, activation or readiness. Distinguish legacy build scenes from Build Profile overrides. Missing metadata, duplicate GUIDs and null scripts require inspection; never regenerate metadata as an automatic repair. GUID resolution covers only selected scopes, so unresolved references can belong to unindexed vendor/registry packages. Static YAML inspection does not reproduce Unity's serializer. Tests-file counts include helpers, not executed test cases.

For live work, separately discover tools actually exposed in the session, identify the exact project instance and scene, check Editor state/ready_for_tools and Console. Use installed package source, reflection and documentation for the real engine/API version. One writer owns Editor state and a scene/prefab operation at a time; after a timeout inspect state before retrying. Do not start a batch Editor while this project's Editor is open.

## Compare recorded CLI and MCP reads

For a new Unity project, run `unity projects create` before adding Studio metadata. Keep the destination empty until Unity creates the project. Verify the resulting root and ProjectVersion.txt, then preview and apply Studio's adopt workflow.

For a bridge check, save the JSON from `unity command editor status --project-path "<root>" --format json` and `unity command console status --project-path "<root>" --format json`. In the same quiet interval call the matching Pipeline MCP status tools on that instance. `tools/list` proves discovery only. Save both `tools/call` results with their text content. Check each call succeeded. Use private files outside the game.

```text
python -I -B "<plugin-root>/tools/probe_session.py" --project "<absolute root>" --version "<expected Unity version>" --editor cli-editor.json --console cli-console.json --mcp-editor mcp-editor.json --mcp-console mcp-console.json
```

The offline check accepts direct status objects or successful CLI data envelopes, including inside MCP text. Exit 0 means the recorded reads agree on a ready, stopped, clean Editor with no reported errors. Exit 1 identifies a blocker. Exit 2 means unverified. Missing fields, an unseeded console, lost history, a changed session, cursor or code load count require fresh paired reads. A moving cursor can reflect ordinary logging. Inspect the interval before recapturing. Keep warnings and scene checks separate. This cannot establish current liveness, scene identity or write access. Never replay a mutation on another channel to test connectivity.

## Verify a recorded marker round trip

Use only with an authorized disposable copy and private captures. The verifier reads files offline. Keep the expected project, version, scene path, unique root name and nonzero position from the test plan. Choose simple ASCII names and exactly representable coordinates.

```text
python -I -B "<plugin-root>/tools/verify_marker.py" --capture "<reports>" --project "<absolute root>" --version "<expected version>" --scene Assets/Room.unity --marker /Marker_42 --position 2 -3 0.5
```

Record one Pipeline MCP writer in a stopped Editor. See `--help` for the four ordered call lists. Save each raw tools/call result as `PHASE-NN-COMMAND.json` with numbering from 01 per phase, e.g. `add-04-gameobject_find.json`. Check absence by exact path before creation. For each reopen, switch to another scene in single mode and back. Between save and undo, independently record the CLI find singleton in `cli-found.json` and the Transform `component get_properties` object in `cli-transform.json`. Save exact scene bytes as `Room.before`, `Room.written` and `Room.after` using the scene stem. Keep a single run per directory.

Exit 0 confirms consistent records for a plain text scene, including the marker's global ID and path, its serialized Transform and local position, absence after deletion and byte-exact rollback. The instance ID must agree within each load and may change on reload. Keep the Editor role, instance name and code load count stable across all phases. Exit 2 leaves the check unverified. Inspect the original requests and actual state before any retry. Never repeat an uncertain mutation. Responses alone cannot establish capture order, the query behind an empty result, visual correctness or current Editor state.

## After an Editor upgrade, Safe Mode or Ignore

Unity treats [bundled plug-ins](https://docs.unity.com/en-us/engine/6000.7/manual/programming-environment/plug-ins/plug-in-inspector) as single assets. Validate the outer .meta file for .bundle, .framework, .plugin and .androidlib directories. Do not repair or regenerate metadata inside signed packages. A scope inside such a directory checks its outer boundary.

When live inspection is requested, explicitly target the open project. Use the CLI from a trusted path. Run `python -I -B "<plugin-root>/tools/upgrade_check.py" --project "<absolute root>" --log "<current Editor.log>"`. Omit the log if its origin is uncertain. Keep the report private. Exit 1 blocks acceptance, 2 means unverified. A zero exit only means no errors were observed.

Ignore allows a broken project to open. Even a ready Editor can report failed compilation. Check the last Bee run, actual console counters and a bounded sample separately. A repeating editor callback can hide compiler errors in the ring buffer. Group by message and first project frame. Never clear the Console, accept a script update, close an owner's Editor or edit a vendor package as part of this check.

Compare changed base class requirements against the installed package source, including custom upscalers. Check editor extensions that reflect private fields or run every update. Reproduce in a disposable copy. Validate a compatible vendor version or minimal version-specific patch separately. Require a fresh compile, quiet update cycle, scene checks and a build before accepting a migration.

## Hand off to a live workflow

For a completed isolated Editor process use the bundled `tools/upgrade_check.py --batch-exit <recorded exit code> --log <single-run Editor log>`. This mode needs no live project. It checks the latest compiler round plus shader, UXML, exception and build diagnostics across the invocation. Review `review_counts` against the original log. Import messages can repeat, including rig warnings and incompatible serialized references. Identify the affected assets and whether they ship before changing data. Never infer a successful migration from a zero exit alone.

On Unity 6.7 check upscaler registration, serialized identifiers, options lookup, actual selection and pipeline recreation together. Exercise modifier keys and global shortcuts outside OnGUI. Validate the first import, a second launch with a warm cache, a real scene and a standalone build. Preserve original project hashes separately from the copy. Never share raw logs, paths or proprietary patches as reusable examples.

On a live import, wait for the domain reload and inspect a fresh log cursor before interpreting buffered errors. An Editor window may compile shader templates that the scene never needs. Compare the exact installed shader includes, check all affected passes with [ShaderUtil](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityeditor/shaderutil) and check a second sample after the import queue settles. Record automatic asset upgrades separately from authored patches.

If a shader fix disappears after a refresh, inspect the package's template tracker, version manifest and importer. For a byte-for-byte template copy, change the selected source as well as the imported output, reimport twice, then reopen the disposable project. Pass `--mirror "<versioned template>" "<generated shader>"` once per confirmed exact copy to upgrade_check.py. This also catches a silent overwrite in batch mode. Do not expect byte equality for transformed code generation. Compare the compiled passes and current error count separately from historical messages.

If a Player build cannot find an audio effect, check the target audio backend and trace mixer GUIDs back through [Resources dependencies](https://docs.unity.com/en-us/engine/6000.7/manual/assets-and-media/assets-managing-runtime/introduction). Even a sample outside the active scene can be packaged. Preserve exposed parameters and verify an isolated build before applying any fix. Never silently enable a second audio backend or remove gameplay effects.

Only when the task includes live work, use the official using-unity topic if available. Start with [Unity CLI](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli) and confirm installed Editors separately from ProjectVersion and the live version. Run `unity command editor status --project-path "<project>"`, check the console and discover operations with `unity command --query <term> --project-path "<project>"`. The supported `unity mcp` offers Pipeline tools to MCP clients. Coplay can provide reflection, scene batches, tests and profiling. Select one channel per operation.

Resolve a versioned API page with `unity docs --url UnityEngine.Camera.fieldOfView --format json` in the project root. Verify the actual URL and version. If it is a search fallback, read the matching manual or installed source. For [Unity 6.7](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67) check the render_graph command family, pipeline and active Viewer before planning a frame query. During upgrades compare package minima and vendor patches on a separate copy first.

The [Asset Library](https://docs.unity.com/en-us/asset-store/asset-library/cli-introduction) and [AI Generators](https://docs.unity.com/en-us/ai/generators-cli/about-generators-cli) are optional CLI extensions. Check installation, rights, target pipeline, organization, consent and cost separately. Never infer permission to import, upload or spend from a login.

Return findings, evidence paths, recommended next checks and limits. Keep static inventory, automated tests, Editor play and human/build play as separate evidence levels. This skill never authorizes project changes, imports, publication, paid calls or changes to user settings.

## Full description (for search)
Read-only Unity inventory, UPM, scenes and upgrade checks. Use for recorded MCP marker rollback checks, editor readiness, migration, Safe Mode, Ignore, compilation failures or repeating exceptions. Триггеры — переход на новую версию Unity, бесконечные ошибки, проверка после Ignore.
