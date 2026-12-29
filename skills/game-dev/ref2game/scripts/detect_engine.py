#!/usr/bin/env python3
"""detect_engine.py - Auto-detect whether the current project directory is Unity or Unreal Engine.

Scans the given directory and its parent directories for engine signatures, version files,
render pipeline configurations, and project manifests.

Usage:
    python detect_engine.py [PATH] [--json]
"""

import os
import sys
import json
import argparse
from pathlib import Path


def detect_unity(root_dir: Path) -> dict | None:
    assets_dir = root_dir / "Assets"
    project_settings_dir = root_dir / "ProjectSettings"
    version_file = project_settings_dir / "ProjectVersion.txt"
    manifest_file = root_dir / "Packages" / "manifest.json"

    # Strong signature: Assets folder and ProjectSettings folder
    if not (assets_dir.is_dir() and project_settings_dir.is_dir()):
        return None

    info = {
        "engine": "unity",
        "project_root": str(root_dir.resolve()),
        "project_name": root_dir.name,
        "version": "unknown",
        "render_pipeline": "Built-in RP",
        "packages": [],
        "features": {
            "urp": False,
            "hdrp": False,
            "input_system": False,
            "cinemachine": False,
            "2d_animation": False,
            "2d_tilemap": False
        }
    }

    # Extract Unity Version
    if version_file.is_file():
        try:
            with open(version_file, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if "m_EditorVersion:" in line:
                        info["version"] = line.split(":", 1)[1].strip()
                        break
        except Exception:
            pass

    # Extract Packages & Pipeline
    if manifest_file.is_file():
        try:
            with open(manifest_file, "r", encoding="utf-8", errors="ignore") as f:
                manifest_data = json.load(f)
                deps = manifest_data.get("dependencies", {})
                info["packages"] = list(deps.keys())

                if "com.unity.render-pipelines.universal" in deps:
                    info["render_pipeline"] = "URP"
                    info["features"]["urp"] = True
                elif "com.unity.render-pipelines.high-definition" in deps:
                    info["render_pipeline"] = "HDRP"
                    info["features"]["hdrp"] = True

                if "com.unity.inputsystem" in deps:
                    info["features"]["input_system"] = True
                if "com.unity.cinemachine" in deps:
                    info["features"]["cinemachine"] = True
                if "com.unity.2d.animation" in deps:
                    info["features"]["2d_animation"] = True
                if "com.unity.2d.tilemap" in deps:
                    info["features"]["2d_tilemap"] = True
        except Exception:
            pass

    return info


def detect_unreal(root_dir: Path) -> dict | None:
    uproject_files = list(root_dir.glob("*.uproject"))
    config_dir = root_dir / "Config"
    content_dir = root_dir / "Content"

    # Strong signature: *.uproject file or Config/DefaultEngine.ini + Content
    if not (uproject_files or (config_dir.is_dir() and content_dir.is_dir())):
        return None

    uproject_path = uproject_files[0] if uproject_files else None
    project_name = uproject_path.stem if uproject_path else root_dir.name

    info = {
        "engine": "unreal",
        "project_root": str(root_dir.resolve()),
        "project_name": project_name,
        "uproject_path": str(uproject_path.resolve()) if uproject_path else None,
        "version": "unknown",
        "render_pipeline": "Lumen / Nanite (UE5)",
        "plugins": [],
        "has_source": (root_dir / "Source").is_dir()
    }

    if uproject_path and uproject_path.is_file():
        try:
            with open(uproject_path, "r", encoding="utf-8", errors="ignore") as f:
                uproj_data = json.load(f)
                info["version"] = str(uproj_data.get("EngineAssociation", "unknown"))
                plugins = uproj_data.get("Plugins", [])
                info["plugins"] = [p.get("Name") for p in plugins if isinstance(p, dict)]
        except Exception:
            pass

    if info["version"].startswith("4."):
        info["render_pipeline"] = "Standard Forward/Deferred (UE4)"

    return info


def scan_directory(start_path: Path, max_parents: int = 5) -> dict:
    curr = start_path.resolve()
    for _ in range(max_parents + 1):
        # Check Unity first
        u_info = detect_unity(curr)
        if u_info:
            return u_info

        # Check Unreal
        ue_info = detect_unreal(curr)
        if ue_info:
            return ue_info

        if curr.parent == curr:
            break
        curr = curr.parent

    return {
        "engine": "unknown",
        "project_root": str(start_path.resolve()),
        "message": "No Unity or Unreal Engine project signature detected."
    }


def main():
    parser = argparse.ArgumentParser(description="Auto-detect Unity or Unreal Engine project.")
    parser.add_argument("path", nargs="?", default=".", help="Project path to inspect (defaults to current dir)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    start_dir = Path(args.path)
    result = scan_directory(start_dir)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    engine = result.get("engine")
    if engine == "unity":
        print(f" Detected Engine: UNITY")
        print(f" Project Root:   {result['project_root']}")
        print(f" Unity Version:  {result.get('version')}")
        print(f" Pipeline:       {result.get('render_pipeline')}")
        feats = [k for k, v in result.get("features", {}).items() if v]
        print(f" Active Modules: {', '.join(feats) if feats else 'standard'}")
    elif engine == "unreal":
        print(f" Detected Engine: UNREAL ENGINE")
        print(f" Project Root:   {result['project_root']}")
        print(f" Project Name:   {result.get('project_name')}")
        print(f" UE Version:     {result.get('version')}")
        print(f" Pipeline:       {result.get('render_pipeline')}")
        print(f" C++ Source:     {'Yes' if result.get('has_source') else 'No (Blueprint only)'}")
    else:
        print(" Unknown Engine: Neither Unity nor Unreal signature found in path or parents.")
        print(f" Searched from:  {result['project_root']}")


if __name__ == "__main__":
    main()
