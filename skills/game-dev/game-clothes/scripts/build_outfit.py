"""Example driver: a complete, rigged outfit on an artist-made base body (default: Quaternius Universal Base
Characters, CC0, 65-bone UE-style skeleton, T pose, front = -Y, arms along X). Copy this file into <Game>/Tools/,
rename it, and change the OUTFIT section; keep the order of the steps.

Run through the shared gate (heavy job):
  python D:/UnrealProjects/_tools/heavy_lock.py --game <Game> -- "D:/steam/steamapps/common/Blender/blender.exe" -b
      --factory-startup -P <Game>/Tools/build_outfit.py -- --base <body.gltf|.glb|.fbx> --name <Hero>
      --out <Game>/asset-library/Models/Original/SK_<Hero> [--clips <clips.glb>] [--render <dir>]

Every number below is DERIVED FROM THE BONES (ctx.landmarks()), so it fits any body of the same rig. When a
pushed-out layer still shows anatomy (muscle, toes, groin), that piece needs a modelled garment
(ctx.modelled + a measured turnaround, see SKILL.md step 5), not more smoothing.
"""
import sys
import os
import math
import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clothes_lib as C

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


BASE, NAME, OUT = opt("--base"), opt("--name", "Hero"), opt("--out", "outfit_out")
CLIPS, RENDER = opt("--clips"), opt("--render")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------------------------- load
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = BASE.lower().rsplit(".", 1)[-1]
if ext in ("gltf", "glb"):
    bpy.ops.import_scene.gltf(filepath=BASE)
else:
    bpy.ops.import_scene.fbx(filepath=BASE)
ARM = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
BODY = max(meshes, key=lambda o: len(o.data.vertices))      # the skin; eyes / brows / teeth stay as they are
BODY.name = "Body"
for o in [o for o in bpy.data.objects if o.type == "MESH" and o not in meshes]:
    bpy.data.objects.remove(o, do_unlink=True)              # stray helper meshes (UBC ships an Icosphere)
ctx = C.Ctx(BODY, ARM)
ctx.slim()                                   # superhero base: no biceps / pecs / abs under the cloth
LM = ctx.landmarks()

# heights and widths from the bones (rest pose, metres)
PELVIS = ctx.head("pelvis").z
CHEST = ctx.head("spine_03").z
NECK = ctx.head("neck_01")
SHOULDER_X = abs(ctx.head("upperarm_l").x)
ELBOW_X = abs(ctx.head("lowerarm_l").x)
WRIST_X = abs(ctx.head("hand_l").x)
KNEE_Z = ctx.head("calf_l").z
ANKLE_Z = ctx.head("foot_l").z


def neck_r(c):
    return math.hypot(c.x, c.y - NECK.y)


# ---------------------------------------------------------------------------------------------- OUTFIT
# Under-layers first, so outer layers clear them (over=...). Offsets: tight 5-8 mm, shirt 8-10, waistcoat 10,
# jacket/coat 18-22, cuffs and lapels 2-3 mm over the cloth they sit on. Thickness 3-6 mm cloth, 8-12 mm leather.
def flat_front(bm):
    """No anatomy under trousers: per 2 cm height, the front of the fork may come no further forward than the
    inner thighs beside it (sc_coat.py flatten_groin)."""
    for zi in range(int((PELVIS - 0.20) * 100), int((PELVIS + 0.02) * 100), 2):
        z = zi / 100
        ys = [v.co.y for v in bm.verts if abs(v.co.z - z) < 0.016 and 0.070 < abs(v.co.x) < 0.105 and v.co.y < 0.03]
        if not ys:
            continue
        lim = min(ys) + 0.006
        for v in bm.verts:
            if abs(v.co.z - z) <= 0.01 and abs(v.co.x) < 0.075 and v.co.y < lim:
                v.co.y = lim + (v.co.y - lim) * 0.15


ctx.layer("Trousers", [lambda c: (PELVIS + 0.07) - c.z,            # waistband
                       lambda c: c.z - (ANKLE_Z + 0.04),           # hem above the shoe
                       lambda c: (SHOULDER_X * 1.6) - abs(c.x)],   # keep the hands out
          0.007, "M_Trousers", smooth=4, thick=0.003, shape=flat_front)

ctx.layer("Shirt", [lambda c: c.z - (PELVIS + 0.02),               # tucked into the trousers, above the fork
                    lambda c: (WRIST_X - 0.01) - abs(c.x),          # sleeve to the wrist
                    lambda c: max(NECK.z - 0.08 - c.z, neck_r(c) - 0.075),    # collar line
                    lambda c: (NECK.z + 0.03) - c.z],               # never above the neck base (else it wraps the head)
          0.009, "M_Shirt", smooth=10, over=("Trousers",), thick=0.003)

# A body copy can only go down to the fork: below it the copy is two leg tubes (reads as shorts). Longer coats,
# skirts and robes are modelled panels with skirt_weights (sc_human.py skirts(), sc_coat.py).
jacket = ctx.layer("Jacket", [lambda c: c.z - (PELVIS + 0.0),      # hem at the hip, above the fork
                              lambda c: (WRIST_X - 0.03) - abs(c.x),
                              lambda c: max(NECK.z - 0.07 - c.z, neck_r(c) - 0.085),
                              lambda c: (NECK.z + 0.035) - c.z],
                   0.020, "M_Jacket", smooth=16, thick=0.006, over=("Shirt", "Trousers"), over_gap=0.006,
                   shape=lambda bm: ctx.sleeve_ease(bm, x0=SHOULDER_X + 0.05), lining_mat="M_Lining")
ctx.elbow_folds(jacket)

CUFF0, CUFF1 = WRIST_X - 0.10, WRIST_X - 0.03


def cuff_flare(bm):
    for v in bm.verts:   # turned-back top edge stands off the sleeve, tapers to the wrist
        t = max(0.0, min(1.0, (abs(v.co.x) - CUFF0) / (CUFF1 - CUFF0)))
        v.co += v.normal * (0.010 * (1.0 - t) ** 1.4 + 0.002)
    C.relax_boundary(bm, 6)


ctx.layer("Cuffs", [lambda c: abs(c.x) - CUFF0, lambda c: CUFF1 - abs(c.x)], 0.026, "M_Facing", smooth=4,
          thick=0.008, over=("Jacket",), over_gap=0.006, post=cuff_flare)

ctx.layer("Collar", [lambda c: c.z - (NECK.z - 0.08), lambda c: (NECK.z + 0.02) - c.z,
                     lambda c: 0.10 - neck_r(c)], 0.010, "M_Facing", smooth=2, thick=0.004, over=("Shirt", "Jacket"))


FOOT_BOX = {}
for sd in (1, -1):   # measured bounds of each bare foot (below the ankle), the last is built 8 mm outside them
    ps = [v.co for v in BODY.data.vertices if v.co.z < ANKLE_Z + 0.03 and v.co.x * sd > 0.03]
    lo = Vector((min(p.x for p in ps), min(p.y for p in ps), 0.0))
    hi = Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps)))
    FOOT_BOX[sd] = ((lo + hi) / 2, (hi - lo) / 2 + Vector((0.008, 0.008, 0.008)))


def shoe_last(bm):
    """Toes never show through leather: below the ankle the boot is pulled onto an ellipsoid last sized from the
    measured foot. The bare foot is deleted later (hide_body drop=), so the shoe is the foot."""
    for v in bm.verts:
        if v.co.z > ANKLE_Z + 0.08:
            continue
        c, r = FOOT_BOX[1 if v.co.x > 0 else -1]
        c = Vector((c.x, c.y, r.z * 0.62))
        d = v.co - c
        q = math.sqrt((d.x / r.x) ** 2 + (d.y / r.y) ** 2 + (d.z / r.z) ** 2)
        if q < 1e-6:
            continue
        p = c + d / q
        p.z = max(p.z, 0.006)
        v.co = v.co.lerp(p, min(1.0, max(0.0, (ANKLE_Z + 0.08 - v.co.z) / 0.05)))


ctx.layer("Boots", [lambda c: (KNEE_Z - 0.06) - c.z], 0.012, "M_Leather", smooth=18, thick=0.004,
          over=("Trousers",), post=shoe_last)   # post: after push-out, or the toes come back

# Belt: a strap ring round the waist, modelled (straight edges), weights from the body then smoothed.
bm = bmesh.new()
z0, NB = PELVIS + 0.04, 64
tree = ctx.layers["Jacket"]
rows = []
for h in (-0.022, 0.022):
    row = []
    for i in range(NB):
        a = 2 * math.pi * i / NB
        far = Vector((math.sin(a), -math.cos(a), 0)) * 0.6
        hit = tree.ray_cast(Vector((0, 0.02, z0 + h)) + far, -far.normalized(), 0.7)
        p = hit[0] if hit[0] is not None else Vector((0, 0, z0 + h)) + far * 0.3
        row.append(bm.verts.new(p + far.normalized() * 0.006))
    rows.append(row)
for i in range(NB):
    j = (i + 1) % NB
    bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
ctx.modelled("Belt", bm, ["M_Leather"], thick=0.005)

# Hat: a rigid prop on the Head bone (lathe profile).
hb = bmesh.new()
top = max(v.co.z for v in BODY.data.vertices)
hc = Vector((0, ctx.head("Head").y + 0.01, top - 0.06))
prof = [(0.0, 0.11), (0.085, 0.11), (0.095, 0.05), (0.15, 0.03), (0.16, 0.022), (0.0, 0.022)]
segs, ring = 40, []
for r, z in prof:
    ring.append([hb.verts.new(hc + Vector((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)))
                 for k in range(segs)])
for a, b in zip(ring, ring[1:]):
    for k in range(segs):
        hb.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
bmesh.ops.remove_doubles(hb, verts=hb.verts[:], dist=1e-5)
bmesh.ops.recalc_face_normals(hb, faces=hb.faces[:])
ctx.rigid("Hat", hb, "M_Felt", "Head")

# review colours (sRGB-ish, linear enough for renders; UE gets its own material instances)
COL = {"M_Trousers": (0.30, 0.26, 0.20), "M_Shirt": (0.85, 0.83, 0.78), "M_Jacket": (0.10, 0.20, 0.42),
       "M_Lining": (0.55, 0.10, 0.10), "M_Facing": (0.62, 0.12, 0.12), "M_Leather": (0.08, 0.05, 0.03),
       "M_Felt": (0.06, 0.06, 0.07)}
for nm, c in COL.items():
    m = bpy.data.materials.get(nm)
    if m and m.node_tree and m.node_tree.nodes.get("Principled BSDF"):
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
for m in [m for o in bpy.data.objects if o.type == "MESH" for m in o.data.materials]:   # a map that failed to load renders pink: give it a flat skin tone instead
    for nd in (m.node_tree.nodes if m and m.node_tree else []):
        if nd.type == "TEX_IMAGE" and (nd.image is None or not nd.image.has_data):
            bs = m.node_tree.nodes.get("Principled BSDF")
            if bs:
                for lk in list(bs.inputs["Base Color"].links):
                    m.node_tree.links.remove(lk)
                bs.inputs["Base Color"].default_value = (0.80, 0.58, 0.45, 1)

# ---------------------------------------------------------------------------------------------- finish
ctx.trim_covered("Shirt", "Jacket")          # shirt faces fully under the jacket can only poke through: gone
ctx.hide_body(far_reach={"Jacket": 0.08}, drop=lambda c: c.z < ANKLE_Z + 0.03,
              under_mat="M_Trousers",
              under_fn=lambda c, cls: (ANKLE_Z < c.z < PELVIS + 0.06) and cls <= {"torso", "thigh", "calf"})
cloth = ["Trousers", "Shirt", "Jacket", "Cuffs", "Collar", "Boots", "Belt", "Hat"]
ctx.uv_by_area(cloth)
for n in ("Jacket", "Shirt", "Trousers"):
    ctx.crease_ao(bpy.data.objects[n])

# posed checks over the clips (if any): print touching pieces and skin through cloth
if CLIPS:
    before = set(bpy.data.actions)
    keep = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=CLIPS)
    for o in set(bpy.data.objects) - keep:
        bpy.data.objects.remove(o, do_unlink=True)
    new = list(set(bpy.data.actions) - before)
    want = ("Idle", "Walk", "Jog", "Sit", "Punch", "Crouch", "Interact", "Pick")   # the poses that break clothes
    acts = [a for w in want for a in new if a.name.startswith(w) and "_RM" not in a.name][:8] or new[:6]
    for act in acts:
        fr = [int(f) for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1, 6)]
        C.poke_through(ARM, act, fr, BODY, ["Shirt", "Jacket", "Trousers"])
        C.clearance(ARM, act, fr, [("Cuffs", ("Hat",)), ("Hat", ("Collar", "Jacket"))])

out_fbx = os.path.join(OUT, "SK_%s.fbx" % NAME)
for o in bpy.context.selected_objects:
    o.select_set(False)
for o in [ARM] + [o for o in bpy.data.objects if o.type == "MESH"]:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=out_fbx, use_selection=True, add_leaf_bones=False, bake_anim=False,
                         mesh_smooth_type="FACE", use_tspace=True, apply_scale_options="FBX_SCALE_ALL",
                         armature_nodetype="NULL", primary_bone_axis="Y", secondary_bone_axis="X")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "SK_%s.blend" % NAME))
C.log("exported", out_fbx)

if RENDER:
    os.makedirs(RENDER, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in
                                                                       bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 900, 900
    sc.render.image_settings.file_format = "JPEG"
    world = bpy.data.worlds.new("Fill")                 # soft grey fill: a black world turns every crease into a "hole"
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.47, 0.5, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sc.world = world
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.rotation_euler = (0.8, 0.2, 0.6)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    tgt = Vector((0, 0, LM["height"] * 0.55))
    for tag, d in (("front", Vector((0, -1, 0))), ("side", Vector((1, 0, 0))), ("back", Vector((0, 1, 0))),
                   ("q34", Vector((0.7, -0.7, 0.15)).normalized())):
        cam.location = tgt + d * 3.2
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(RENDER, "%s_%s.jpg" % (NAME, tag))
        bpy.ops.render.render(write_still=True)
