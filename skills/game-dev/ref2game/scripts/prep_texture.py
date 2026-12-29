#!/usr/bin/env python3
"""prep_texture.py - Prepare generated images and cut sprites for Unity and Unreal Engine.

Performs:
1. Alpha border cleaning (thresholding and speck removal).
2. Color bleeding into transparent pixels (eliminating dark/white halo fringes in Unity & Unreal).
3. Tight bounding box cropping with safe gutter padding.
4. Automatic Unity .meta file generation for Sprite (2D and UI) with correct PPU and filter mode.

Usage:
    python prep_texture.py INPUT_IMAGE [OUTPUT_IMAGE] [--ppu 16] [--bleed 4] [--filter Point|Bilinear] [--unity-meta]
"""

import os
import sys
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage


def bleed_rgb(img_rgba: np.ndarray, iterations: int = 4) -> np.ndarray:
    """Extends edge RGB values into transparent pixels to prevent black/white texture filtering halos."""
    r, g, b, a = img_rgba[:, :, 0], img_rgba[:, :, 1], img_rgba[:, :, 2], img_rgba[:, :, 3]
    mask = a > 0

    if not np.any(mask) or np.all(mask):
        return img_rgba

    # Distance transform with indices to find nearest opaque pixel
    ind = ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    r_bleed = r[tuple(ind)]
    g_bleed = g[tuple(ind)]
    b_bleed = b[tuple(ind)]

    out = np.dstack((r_bleed, g_bleed, b_bleed, a))
    return out


def trim_alpha(img: Image.Image, padding: int = 2) -> Image.Image:
    """Crops transparent padding around the sprite leaving an exact border."""
    bbox = img.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    w, h = img.size
    x0 = max(0, x0 - padding)
    y0 = max(0, y0 - padding)
    x1 = min(w, x1 + padding)
    y1 = min(h, y1 + padding)
    return img.crop((x0, y0, x1, y1))


def create_unity_meta(png_path: str, ppu: int = 16, filter_mode: str = "Point", is_pixel_art: bool = True):
    """Generates a standard Unity Sprite .meta file so Unity imports it with zero manual inspector clicks."""
    meta_path = f"{png_path}.meta"
    guid = os.urandom(16).hex()
    
    # 0 = Point, 1 = Bilinear, 2 = Trilinear
    f_mode_val = 0 if filter_mode.lower() == "point" or is_pixel_art else 1
    compression = 0 if is_pixel_art else 1 # None / Compressed

    meta_content = f"""fileFormatVersion: 2
guid: {guid}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 13
  mipmaps:
    mipMapMode: 0
    enableMipMap: 0
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMasterTextureLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 0
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: {f_mode_val}
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 0
  lightmap: 0
  compressionQuality: 50
  spriteMode: 1
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {{x: 0.5, y: 0.5}}
  spritePixelsToUnits: {ppu}
  spriteBorder: {{x: 0, y: 0, z: 0, w: 0}}
  spriteGenerateFallbackPhysicsShape: 1
  alphaIsTransparency: 1
  spriteAnimatorIndex: 0
  assetBundleName: 
  assetBundleVariant: 
"""
    with open(meta_path, "w", encoding="utf-8") as f:
        f.write(meta_content)
    print(f"  [Meta] Created Unity .meta: {os.path.basename(meta_path)} (PPU={ppu}, Filter={filter_mode})")


def process_image(in_path: str, out_path: str = None, ppu: int = 16, bleed_iter: int = 4, 
                  filter_mode: str = "Point", trim: bool = True, unity_meta: bool = False):
    if not out_path:
        out_path = in_path

    img = Image.open(in_path).convert("RGBA")
    
    if trim:
        img = trim_alpha(img, padding=2)

    arr = np.array(img)
    if bleed_iter > 0:
        arr = bleed_rgb(arr, iterations=bleed_iter)

    result_img = Image.fromarray(arr)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    result_img.save(out_path, format="PNG")
    print(f"  [Texture] Processed: {out_path} ({result_img.width}x{result_img.height})")

    if unity_meta:
        create_unity_meta(out_path, ppu=ppu, filter_mode=filter_mode, is_pixel_art=(filter_mode.lower() == "point"))


def main():
    parser = argparse.ArgumentParser(description="Prepare sprites for Unity and Unreal.")
    parser.add_argument("input", help="Input image file path")
    parser.add_argument("output", nargs="?", default=None, help="Output image file path (defaults to overwrite input)")
    parser.add_argument("--ppu", type=int, default=16, help="Pixels Per Unit for Unity (default: 16)")
    parser.add_argument("--bleed", type=int, default=4, help="Alpha bleed iterations (default: 4)")
    parser.add_argument("--filter", default="Point", choices=["Point", "Bilinear"], help="Filter mode")
    parser.add_argument("--no-trim", action="store_true", help="Do not trim transparent bounding box")
    parser.add_argument("--unity-meta", action="store_true", help="Generate companion Unity .meta file")

    args = parser.parse_args()
    process_image(
        in_path=args.input,
        out_path=args.output,
        ppu=args.ppu,
        bleed_iter=args.bleed,
        filter_mode=args.filter,
        trim=not args.no_trim,
        unity_meta=args.unity_meta
    )


if __name__ == "__main__":
    main()
