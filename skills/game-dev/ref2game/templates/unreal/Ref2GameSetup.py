"""Ref2GameSetup.py - Unreal Engine Python Automation Script

Automates directory setup, texture import, and basic actor placement
inside Unreal Engine 5 Editor.

Run inside Unreal Engine Editor Output Log:
    py "path/to/Ref2GameSetup.py"
or via command-line / Unreal MCP.
"""

import os
try:
    import unreal
except ImportError:
    unreal = None

def setup_ref2game_folders():
    if not unreal:
        print("[Ref2Game] Unreal module not available outside Unreal Editor.")
        return

    editor_asset_subsystem = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    
    folders = [
        "/Game/Ref2Game",
        "/Game/Ref2Game/Art",
        "/Game/Ref2Game/Art/Sprites",
        "/Game/Ref2Game/Art/Backgrounds",
        "/Game/Ref2Game/Blueprints",
        "/Game/Ref2Game/Maps",
        "/Game/Ref2Game/Materials",
        "/Game/Ref2Game/Effects",
    ]
    
    for f in folders:
        if not editor_asset_subsystem.does_directory_exist(f):
            editor_asset_subsystem.make_directory(f)
            print(f"[Ref2Game] Created folder: {f}")

    print("[Ref2Game] Directory scaffolding complete.")

def import_texture_to_unreal(file_path, destination_path="/Game/Ref2Game/Art/Sprites", is_pixel_art=True):
    if not unreal:
        print("[Ref2Game] Unreal module not available outside Unreal Editor.")
        return None

    task = unreal.AssetImportTask()
    task.filename = file_path
    task.destination_path = destination_path
    task.destination_name = os.path.splitext(os.path.basename(file_path))[0]
    task.replace_existing = True
    task.automated = True
    task.save = True

    # Factory configuration
    factory = unreal.TextureFactory()
    task.factory = factory

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported_asset = task.get_objects()[0] if task.get_objects() else None

    if imported_asset and is_pixel_art:
        # Configure for pixel art (no mips, nearest filter)
        imported_asset.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        imported_asset.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
        imported_asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        unreal.EditorAssetLibrary.save_loaded_asset(imported_asset)
        print(f"[Ref2Game] Configured pixel art texture: {imported_asset.get_name()}")

    return imported_asset

if __name__ == "__main__":
    setup_ref2game_folders()
