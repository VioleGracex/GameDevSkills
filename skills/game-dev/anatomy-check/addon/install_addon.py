"""Put the Anatomy Check panel into Blender.   python install_addon.py [--blender-version 5.3] [--dest <addons folder>]
Then in Blender: Edit > Preferences > Add-ons, tick "Anatomy Check". The panel is in the 3D view, N key, tab Anatomy."""
import argparse, glob, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); p = argparse.ArgumentParser(description=__doc__); p.add_argument("--blender-version", default=""); p.add_argument("--dest", default=""); a = p.parse_args()
base = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/Library/Application Support"), "Blender Foundation" if os.name == "nt" else "", "Blender")
v = a.blender_version or max((os.path.basename(x) for x in glob.glob(os.path.join(base, "[0-9]*.[0-9]*"))), key=lambda x: tuple(map(int, x.split("."))), default="")
if not (a.dest or v): sys.exit("No Blender settings folder found. Start Blender once, or pass --dest.")
d = os.path.join(a.dest or os.path.join(base, v, "scripts", "addons"), "anatomy_check"); os.makedirs(d, exist_ok=True); shutil.copy2(os.path.join(H, "anatomy_check", "__init__.py"), d)
s = os.path.join(os.path.dirname(H), "scripts", "anatomy_check.py"); open(os.path.join(d, "tool_path.txt"), "w", encoding="utf-8").write(sys.executable + "\n" + s + "\n")
print("Installed to", d); print("Checker:", s); print("Now tick it: Edit > Preferences > Add-ons > Anatomy Check")
