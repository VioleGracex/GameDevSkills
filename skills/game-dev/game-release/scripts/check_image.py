"""Check one picture against a store's size rules (sizes: references/store_images.md).

    python check_image.py steam-small capsule.png
Exit 1 when it breaks a rule. Needs Pillow. It can't judge the art, the text or your rights to it.
"""
import os, sys

EXACT = {"steam-header": (920, 430), "steam-small": (462, 174), "steam-main": (1232, 706), "steam-vertical": (748, 896),
         "steam-background": (1438, 810), "steam-library": (600, 900), "steam-library-header": (920, 430),
         "steam-hero": (3840, 1240), "google-icon": (512, 512), "google-feature": (1024, 500)}
OTHER = ("steam-shot", "steam-logo", "google-shot", "itch-cover")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in (*EXACT, *OTHER):
        print(__doc__, "\nNames:", ", ".join([*EXACT, *OTHER])); return 2
    try:
        from PIL import Image
    except ImportError:
        print("ERROR: needs Pillow: pip install pillow"); return 2
    slot, path = sys.argv[1:]; bad = []
    try:
        with Image.open(path) as im:
            im.load(); (w, h), fmt = im.size, im.format
            alpha = "A" in im.getbands() or "transparency" in im.info
            clear = alpha and im.convert("RGBA").getchannel("A").getextrema()[0] < 255
    except (OSError, ValueError) as e:
        print("ERROR:", e); return 2
    kb = os.path.getsize(path) / 1024
    if slot in EXACT and (w, h) != EXACT[slot]: bad.append(f"must be {EXACT[slot][0]}x{EXACT[slot][1]}")
    if fmt not in ("PNG", "JPEG"): bad.append("must be PNG or JPEG")
    if slot == "steam-shot" and (w < 1920 or h < 1080 or abs(w / h - 16 / 9) > .01): bad.append("must be 16:9 and at least 1920x1080")
    if slot == "steam-logo":
        if w > 1280 or h > 720 or (w != 1280 and h != 720): bad.append("must be 1280 wide and/or 720 tall")
        if fmt != "PNG" or not clear: bad.append("must be a PNG with a see-through background")
    if slot == "google-icon" and (fmt != "PNG" or not alpha or kb > 1024): bad.append("must be a 32-bit PNG with alpha, up to 1024 KB")
    if slot in ("google-feature", "google-shot") and alpha: bad.append("must have no alpha")
    if slot == "google-shot" and (min(w, h) < 320 or max(w, h) > 3840 or max(w, h) > 2.3 * min(w, h) or kb > 8192):
        bad.append("sides 320 to 3840, long side at most 2.3 x short side, up to 8 MB")
    if slot == "itch-cover" and (w < 315 or abs(w / h - 1.26) > .01): bad.append("must have the shape 315:250, at least 315 wide")
    print(f"{path}: {w}x{h} {fmt} {kb:.0f} KB"); [print("FAIL ", b) for b in bad]
    if not bad: print("OK for", slot, "(size and file only; look at it small, too)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
