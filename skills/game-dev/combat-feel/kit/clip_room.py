"""Clip room: how much free space a clip needs round the character, measured before it goes into a game.

Why (person, 23 Dec): a kick that carries the body away from its capsule goes into the wall, and a death that falls
backwards lies inside it. The capsule only guards the root, so the room must be known per clip and swept in game.

  python _tools/heavy_lock.py --game <Game> -- <blender.exe> -b --factory-startup -P _tools/clip_room.py -- [--radius 34] [--scale 1] [--weapon 150,110] [--two 1] [--md <out.md>] <clip.fbx|file.blend> [...]

Prints a table in cm, measured from where the character stands at the first frame, in its own directions:
  forward/back/left/right/up  farthest any bone gets (bone joints + 6 cm of flesh; a held weapon: --weapon)
  drift                       farthest the pelvis gets from its start: the capsule must travel with it
  ROOM                        FITS (inside --radius), REACH (a stride or arm swing up to 30 cm past it, body stays put: the reach
                              probe of gate CL-9 is enough) or SWEEP (needs the sweep and wall answer of MOTION_AND_CONTACT 6)
--scale: the character's in-game scale.
--weapon <front>[,<behind>]: cm of the held weapon past the right fist, tip side (thumb side) and other side; both ends count.
--two 1: held in both hands, the shaft runs from the right hand through the left. See _reference/rules/WEAPON_CLIPPING.md.
 Exit 0 = measured, 2 = some clip could not be measured (never a pass).
"""
import bpy, sys, os, re
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {"--radius": "34", "--scale": "1", "--md": "", "--weapon": "", "--two": ""}
for k in opt:
    if k in A:
        i = A.index(k); opt[k] = A[i + 1]; A = A[:i] + A[i + 2:]
R, SC, FLESH = float(opt["--radius"]), float(opt["--scale"]), 6.0
WEAPON = [float(x) for x in opt["--weapon"].split(",")] if opt["--weapon"] else []
MD = os.path.abspath(opt["--md"]) if opt["--md"] else ""


def pick(names, *pats):
    for p in pats:
        for n in names:
            if re.search(p, n.lower().split(":")[-1]):
                return n


rows, unknown = [], 0
for path in [os.path.abspath(a) for a in A]:
    if path.lower().endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=path)
    sc = bpy.context.scene
    unit = 100.0 * sc.unit_settings.scale_length * SC
    done = 0
    for rig in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
        names = [b.name for b in rig.data.bones if not re.search(r"(^|_)ik(_|$)|^vb |camera|interaction|center_of_mass|pole", b.name.lower())]
        pel = pick(names, r"^(pelvis|hips?|def-?hips?)$", r"pelvis|hips")
        tl = pick(names, r"^thigh_l$", r"(thigh|upleg|upperleg).*(_l|\.l|left)$|left(up|upper)?leg$")
        tr = pick(names, r"^thigh_r$", r"(thigh|upleg|upperleg).*(_r|\.r|right)$|right(up|upper)?leg$")
        if not (pel and tl and tr):
            continue
        for act in list(bpy.data.actions):
            ad = rig.animation_data_create(); ad.action = act
            if getattr(ad, "action_suitable_slots", None):      # Blender 4.4+: without a slot nothing plays
                ad.action_slot = ad.action_suitable_slots[0]
            f0, f1 = (int(round(x)) for x in act.frame_range)
            P = lambda n: rig.matrix_world @ rig.pose.bones[n].head
            fist = [pick(names, *q) for q in ((r"^index_0?1_r$", r"index.*1.*(_r|\.r|right)$|right.*index.*1$"), (r"^pinky_0?1_r$", r"pinky.*1.*(_r|\.r|right)$|right.*pinky.*1$"),
                                              (r"^middle_0?1_r$", r"middle.*1.*(_r|\.r|right)$|right.*middle.*1$"), (r"^middle_0?1_l$", r"middle.*1.*(_l|\.l|left)$|left.*middle.*1$"))]
            if WEAPON and (not all(fist[:3]) or (opt["--two"] and not fist[3])):
                print(f"CLIP-ROOM-UNKNOWN {os.path.basename(path)} {act.name}: --weapon needs the finger bones"); unknown += 1; continue
            def ends():      # both ends of the held weapon, in the world
                if not WEAPON: return []
                g = P(fist[2]); ax = (P(fist[3]) - g if opt["--two"] else P(fist[0]) - P(fist[1])).normalized()
                return [g + ax * (WEAPON[0] / unit)] + [g - ax * (x / unit) for x in WEAPON[1:2]]
            sc.frame_set(f0)
            org = P(pel).copy(); side = P(tl) - P(tr); side.z = 0
            if side.length < 1e-6:
                continue
            left = side.normalized(); fwd = left.cross(Vector((0, 0, 1))).normalized()
            floor = min((rig.matrix_world @ rig.pose.bones[n].head).z for n in names)
            m = dict(forward=(0, f0), back=(0, f0), left=(0, f0), right=(0, f0), up=(0, f0), drift=(0, f0)); moved = 0
            first = {n: P(n).copy() for n in names}
            for f in range(f0, f1 + 1):
                sc.frame_set(f)
                for n in names + ends():
                    if isinstance(n, str) and not moved and (P(n) - first[n]).length * unit > 0.1:
                        moved = 1
                    for w in (P(n) if isinstance(n, str) else n,):
                        d = w - org
                        for k, v in (("forward", d.dot(fwd)), ("back", -d.dot(fwd)), ("left", d.dot(left)), ("right", -d.dot(left)), ("up", w.z - floor)):
                            v = v * unit + FLESH
                            if v > m[k][0]: m[k] = (v, f)
                d = P(pel) - org; d.z = 0
                if d.length * unit > m["drift"][0]: m["drift"] = (d.length * unit, f)
            if not moved:
                print(f"CLIP-ROOM-UNKNOWN {os.path.basename(path)} {act.name}: no bone moves (wrong action or slot)"); unknown += 1; continue
            done += 1
            wide = max(m[k][0] for k in ("forward", "back", "left", "right"))
            rows.append((os.path.splitext(os.path.basename(path))[0], act.name, m, "FITS" if wide <= R else "REACH" if wide <= R + 30 and m["drift"][0] <= 10 else "SWEEP"))
    if not done:
        print(f"CLIP-ROOM-UNKNOWN {path}: no clip on a rig with a pelvis and two thighs"); unknown += 1

out = [f"Capsule radius {R:g} cm. Farthest reach in cm (frame).", "",
       "| Clip | Forward | Back | Left | Right | Up | Drift | Room |", "|---|---|---|---|---|---|---|---|"]
for file, act, m, v in rows:
    out.append(f"| {file} | " + " | ".join(f"{m[k][0]:.0f} (f{m[k][1]})" for k in ("forward", "back", "left", "right", "up", "drift")) + f" | {v} |")
print("\n".join(out))
if MD:
    open(MD, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("CLIP-ROOM-DONE %d clip(s), %d unknown" % (len(rows), unknown))
sys.exit(2 if unknown or not rows else 0)
