#!/usr/bin/env python3
"""pack_manifest.py - Scan generated assets, compile assets_manifest.json, and generate a visual HTML gallery.

Usage:
    python pack_manifest.py [ASSET_DIR] [--out-html] [--title "My Asset Pack"]
"""

import os
import sys
import json
import argparse
from pathlib import Path
from PIL import Image


def parse_unity_meta(meta_path: Path) -> dict:
    info = {"ppu": 16, "border": [0, 0, 0, 0], "filter_mode": "Point"}
    if not meta_path.is_file():
        return info
    try:
        with open(meta_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            for line in lines:
                if "spritePixelsToUnits:" in line:
                    info["ppu"] = float(line.split(":")[1].strip())
                elif "filterMode:" in line:
                    f_val = line.split(":")[1].strip()
                    info["filter_mode"] = "Point" if f_val == "0" else "Bilinear"
                elif "spriteBorder:" in line:
                    # format: {x: 24, y: 24, z: 24, w: 24}
                    raw = line.split(":", 1)[1].strip().strip("{}")
                    parts = dict(p.strip().split(":") for p in raw.split(",") if ":" in p)
                    l = int(parts.get("x", 0))
                    b = int(parts.get("y", 0))
                    r = int(parts.get("z", 0))
                    t = int(parts.get("w", 0))
                    info["border"] = [l, b, r, t]
    except Exception:
        pass
    return info


def classify_asset(filename: str) -> str:
    fn = filename.lower()
    if any(k in fn for k in ["panel", "button", "btn", "bar", "slot", "frame", "card", "badge", "tab", "dialog"]):
        return "UI_Containers"
    if any(k in fn for k in ["body", "torso", "head", "arm", "leg", "limb", "hero", "enemy", "npc", "rig", "part"]):
        return "Characters_Rigs"
    if any(k in fn for k in ["bg", "sky", "far", "mid", "near", "parallax", "backdrop", "cloud", "mountain"]):
        return "Environment_Parallax"
    if any(k in fn for k in ["tile", "ground", "platform", "wall", "floor", "grass", "cliff"]):
        return "Terrain_Tiles"
    return "Props_Icons"


def build_manifest(asset_dir: Path, title: str = "Ref2Assets Pack", create_html: bool = True):
    asset_dir = asset_dir.resolve()
    manifest = {
        "title": title,
        "asset_dir": str(asset_dir),
        "total_assets": 0,
        "categories": {
            "UI_Containers": [],
            "Characters_Rigs": [],
            "Environment_Parallax": [],
            "Terrain_Tiles": [],
            "Props_Icons": []
        }
    }

    png_files = sorted(list(asset_dir.rglob("*.png")))
    manifest["total_assets"] = len(png_files)

    for png in png_files:
        meta_file = png.with_suffix(".png.meta")
        meta_info = parse_unity_meta(meta_file)
        
        try:
            with Image.open(png) as im:
                w, h = im.size
                has_alpha = (im.mode == "RGBA")
        except Exception:
            w, h = 0, 0
            has_alpha = False

        cat = classify_asset(png.name)
        border = meta_info.get("border", [0, 0, 0, 0])
        is_9slice = any(b > 0 for b in border)

        entry = {
            "name": png.stem,
            "filename": png.name,
            "relative_path": str(png.relative_to(asset_dir)).replace("\\", "/"),
            "width": w,
            "height": h,
            "has_alpha": has_alpha,
            "is_9slice": is_9slice,
            "borders": {
                "left": border[0],
                "bottom": border[1],
                "right": border[2],
                "top": border[3]
            },
            "ppu": meta_info.get("ppu", 16),
            "filter_mode": meta_info.get("filter_mode", "Point")
        }
        manifest["categories"][cat].append(entry)

    json_path = asset_dir / "assets_manifest.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"[Manifest] Generated: {json_path} ({manifest['total_assets']} assets)")

    if create_html:
        html_path = asset_dir / "asset_pack_gallery.html"
        generate_html_gallery(manifest, html_path)
        print(f"[Gallery] Generated interactive gallery: {html_path}")


def generate_html_gallery(manifest: dict, out_html: Path):
    cards_html = ""
    for cat_name, items in manifest["categories"].items():
        if not items:
            continue
        cards_html += f'<h2 class="cat-title">{cat_name.replace("_", " ")} ({len(items)})</h2>\n<div class="grid">\n'
        for it in items:
            slice_badge = f'<span class="badge slice-badge">9-Slice [{it["borders"]["left"]}, {it["borders"]["bottom"]}, {it["borders"]["right"]}, {it["borders"]["top"]}]</span>' if it["is_9slice"] else ''
            cards_html += f"""
            <div class="card">
                <div class="preview-box">
                    <img src="{it['relative_path']}" alt="{it['name']}">
                </div>
                <div class="card-info">
                    <div class="card-name">{it['name']}</div>
                    <div class="card-meta">{it['width']}x{it['height']} px | PPU: {it['ppu']} | {it['filter_mode']}</div>
                    {slice_badge}
                </div>
            </div>
            """
        cards_html += '</div>\n'

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{manifest['title']} - Ref2Assets Gallery</title>
<style>
  body {{ margin: 0; padding: 24px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #f8fafc; }}
  h1 {{ margin: 0 0 8px 0; font-size: 26px; color: #38bdf8; }}
  .subtitle {{ color: #94a3b8; margin-bottom: 24px; font-size: 14px; }}
  .cat-title {{ color: #e2e8f0; font-size: 18px; margin: 28px 0 12px; border-bottom: 1px solid #334155; padding-bottom: 6px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 8px; overflow: hidden; display: flex; flex-direction: column; }}
  .preview-box {{ height: 140px; background: repeating-conic-gradient(#1e293b 0% 25%, #0f172a 0% 50%) 50% / 16px 16px; display: flex; align-items: center; justify-content: center; padding: 12px; }}
  .preview-box img {{ max-width: 100%; max-height: 100%; object-fit: contain; image-rendering: pixelated; }}
  .card-info {{ padding: 12px; }}
  .card-name {{ font-weight: 600; font-size: 13px; color: #f1f5f9; margin-bottom: 4px; word-break: break-all; }}
  .card-meta {{ font-size: 11px; color: #94a3b8; }}
  .badge {{ display: inline-block; font-size: 10px; padding: 2px 6px; border-radius: 4px; margin-top: 6px; font-weight: 600; }}
  .slice-badge {{ background: #0284c7; color: #f0f9ff; }}
</style>
</head>
<body>
<h1>{manifest['title']}</h1>
<div class="subtitle">Generated by ref2assets | Total Assets: {manifest['total_assets']}</div>
{cards_html}
</body>
</html>"""

    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html_content)


def main():
    parser = argparse.ArgumentParser(description="Compile Ref2Assets manifest and gallery.")
    parser.add_argument("asset_dir", nargs="?", default=".", help="Directory containing generated assets")
    parser.add_argument("--title", default="Ref2Assets Pack", help="Title for the pack and gallery")
    parser.add_argument("--no-html", action="store_true", help="Do not generate HTML gallery")
    args = parser.parse_args()

    build_manifest(Path(args.asset_dir), title=args.title, create_html=not args.no_html)


if __name__ == "__main__":
    main()
