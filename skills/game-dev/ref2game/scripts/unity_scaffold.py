#!/usr/bin/env python3
"""unity_scaffold.py - Scaffold Ref2Game folder structure and C# starter scripts in a Unity project.

Copies the production-grade game feel and rig scripts directly into the Unity project's
Assets/Ref2Game directory so they compile immediately upon opening or focusing Unity.

Usage:
    python unity_scaffold.py [PROJECT_ROOT] [--namespace CustomNS]
"""

import os
import sys
import shutil
import argparse
from pathlib import Path


def scaffold_unity_project(project_root: Path):
    project_root = project_root.resolve()
    assets_dir = project_root / "Assets"
    
    if not assets_dir.is_dir():
        print(f"[Error] '{project_root}' is not a valid Unity project (no 'Assets' directory found).")
        sys.exit(1)

    ref2game_dir = assets_dir / "Ref2Game"
    scripts_dir = ref2game_dir / "Scripts"
    art_dir = ref2game_dir / "Art" / "Sprites"
    scenes_dir = ref2game_dir / "Scenes"
    prefabs_dir = ref2game_dir / "Prefabs"

    for d in [scripts_dir, art_dir, scenes_dir, prefabs_dir]:
        d.mkdir(parents=True, exist_ok=True)
        print(f"  [Folder] Created/verified: {d.relative_to(project_root)}")

    # Source templates directory
    skill_root = Path(__file__).resolve().parent.parent
    templates_dir = skill_root / "templates" / "unity"

    if templates_dir.is_dir():
        for cs_file in templates_dir.glob("*.cs"):
            dest_file = scripts_dir / cs_file.name
            shutil.copy2(cs_file, dest_file)
            print(f"  [Script] Installed: Assets/Ref2Game/Scripts/{cs_file.name}")
    else:
        print(f"[Warning] Templates directory not found at {templates_dir}")

    print("\n[Ref2Game] Unity scaffolding complete!")
    print(f"Base location: {ref2game_dir.relative_to(project_root)}")


def main():
    parser = argparse.ArgumentParser(description="Scaffold Ref2Game structure inside a Unity project.")
    parser.add_argument("project_root", nargs="?", default=".", help="Root path of the Unity project")
    args = parser.parse_args()

    scaffold_unity_project(Path(args.project_root))


if __name__ == "__main__":
    main()
