"""colorsheet.py - flat-colour anatomy / animation verification sheets, rendered and measured in Blender.

Run (Blender 4.2+ / 5.x, background):
  blender -b --factory-startup --python colorsheet.py -- render  --config job.json
  blender -b --factory-startup --python colorsheet.py -- inspect --config job.json   (rig classification only, no renders)

What it does
  1. Loads the scene: a .blend, and/or characters and clips imported from FBX / GLB / glTF.
  2. Classifies every bone of every rig into side (L/R/centre) and segment (upper arm, forearm, hand, thigh,
     shin, foot, spine, head, tail, wing, other limb chain) from names (UE, Mixamo, Rigify, Mesh2Motion, MakeHuman,
     Blender .L/.R, generic) with a topology + rest-pose fallback for anything unnamed (creatures).
  3. Paints every face with its segment colour (strongest vertex-group weight), props gold, other bodies grey.
  4. For each phase x area: renders frames (rows) x views (columns), solid and optional x-ray, stamped tiles.
  5. Measures every rendered frame: prop contact gap, limb inside another body, hand/limb inside own torso,
     joint bends past limits, characters too close, feet below the floor. Each finding is projected into
     every tile where it is visible and written as marks for annotate.py.
Outputs (in "out", ASCII path only):
  <phase>_<area>.jpg            the sheet
  <phase>_<area>.marks.json     auto marks (pixel boxes on the sheet) -> annotate.py draw
  findings.json                 every measured fault (frame, kind, value, limit, world point)
  rig_map.json                  bone -> side/segment per rig (check it once per new rig)
See ../SKILL.md and ../references/config.md for the job file.
"""
import bpy, sys, os, json, math, re
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CMD = argv[0] if argv else "render"
cfg = json.load(open(argv[argv.index("--config") + 1], encoding="utf-8"))
OUT = cfg["out"]
if any(ord(ch) > 127 for ch in OUT): sys.exit("ERROR: 'out' must be an ASCII-only path (Blender cannot write non-ASCII paths on some Windows setups): " + OUT)
TMP = os.path.join(OUT, "_tiles"); os.makedirs(TMP, exist_ok=True)
FPS = cfg.get("fps", 30); R = int(cfg.get("tile_px", 640))
LIM = {"contact_gap_cm": 1.0, "penetration_cm": 1.0, "wrist_bend_deg": 70, "elbow_bend_deg": 155, "knee_bend_deg": 160,
       "spacing_cm": 0, "floor_cm": 2.0, "sample_every": 3}
LIM.update(cfg.get("limits", {}))

# ---------------------------------------------------------------- scene loading
def imp(path):
    before = set(bpy.data.objects); ext = os.path.splitext(path)[1].lower()
    if ext == ".fbx": bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    elif ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".blend":
        with bpy.data.libraries.load(path) as (a, b): b.objects = list(a.objects); b.actions = list(a.actions)
        for o in b.objects:
            if o: bpy.context.scene.collection.objects.link(o)
    else: sys.exit("ERROR: unsupported file " + path)
    return [o for o in bpy.data.objects if o not in before]

if cfg.get("blend"): bpy.ops.wm.open_mainfile(filepath=cfg["blend"])
else: bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ARMS = {}
for i, c in enumerate(cfg["characters"]):
    new = imp(c["file"]) if c.get("file") else []
    if c.get("armature"): arm = bpy.data.objects.get(c["armature"])
    else:
        pool = [o for o in (new or bpy.data.objects) if o.type == "ARMATURE" and o not in ARMS.values()]
        arm = pool[0] if pool else None
    if not arm: sys.exit("ERROR: no armature for character %d (%s); set 'armature' or 'file'" % (i, c.get("name")))
    c["_arm"] = arm; c.setdefault("name", arm.name); ARMS[c["name"]] = arm
    for clip in c.get("clip_files", []):       # extra FBX/GLB files that only carry animation
        for o in imp(clip):
            if o.type in ("ARMATURE", "MESH"): bpy.data.objects.remove(o, do_unlink=True)
    if "location" in c: arm.location = c["location"]
    if "rotation_deg" in c: arm.rotation_euler = [math.radians(v) for v in c["rotation_deg"]]
for p in cfg.get("prop_files", []): imp(p)

def find_action(name):
    a = bpy.data.actions.get(name)
    if a: return a
    hits = [x for x in bpy.data.actions if name.lower() in x.name.lower()]
    if len(hits) == 1: return hits[0]
    sys.exit("ERROR: action '%s' not found (%s). Available: %s" % (name, "ambiguous" if hits else "none", ", ".join(x.name for x in bpy.data.actions)[:2000]))

def use(arm, name):
    a = find_action(name); arm.animation_data_create(); arm.animation_data.action = a
    if hasattr(a, "slots") and a.slots:
        try: arm.animation_data.action_slot = a.slots[0]
        except Exception: pass
    return int(a.frame_range[0]), int(round(a.frame_range[1]))

# ---------------------------------------------------------------- rig classification
SEG_WORDS = [   # (segment, regex on the lower-case bone name with side tokens removed); first match wins
    ("hand",  r"(hand|wrist|palm|thumb|index|middle|ring|pinky|pinkie|finger|metacarp|^f_|carpal)"),
    ("fore",  r"(lowerarm|forearm|lower_arm|elbow|lowarm|ulna|radius|arm_?lower|arm_?02|armtwist2)"),
    ("upper", r"(upperarm|upper_arm|uparm|humerus|^arm$|^arm_|leftarm|rightarm|arm_?upper|arm_?01|^arm\d)"),
    ("clav",  r"(clavicle|collar|shoulder|scapula)"),
    ("foot",  r"(foot|toe|ball|ankle|heel|phalan)"),
    ("shin",  r"(calf|shin|lowerleg|lower_leg|knee|tibia|leg_?lower|leg_?02|^leg$|^leg_)"),
    ("thigh", r"(thigh|upleg|upperleg|upper_leg|femur|leg_?upper|leg_?01|hip_?[lr]?$)"),
    ("head",  r"(head|neck|jaw|eye|skull|face|brow|lip|cheek|tongue|ear|nose|teeth)"),
    ("tail",  r"(tail)"),
    ("wing",  r"(wing|feather)"),
    ("spine", r"(spine|pelvis|hips|chest|torso|abdomen|belly|root|cog|body|ribcage|waist)"),
]
SIDE_RE = [(r"(^|[^a-z])(left|lft)([^a-z]|$)|^left|left$", "L"), (r"(^|[^a-z])(right|rgt)([^a-z]|$)|^right|right$", "R"),
           (r"([._\- ]l$|[._\-]l[._\-]|^l[._\- ])", "L"), (r"([._\- ]r$|[._\-]r[._\-]|^r[._\- ])", "R")]
def strip_side(n):
    n = re.sub(r"^(mixamorig\d*:|def[-_]|org[-_]|mch[-_]|cc_base_|bip\d*[ _]|b_|bn_|j_|jnt_)", "", n)
    n = re.sub(r"(left|right|lft|rgt)", "", n); n = re.sub(r"([._\- ][lr]$|^[lr][._\- ]|[._\-][lr](?=[._\-]))", "", n)
    return n.strip("._- ")
def classify(arm):
    """bone name -> (side, segment). Names first; unnamed limb chains by topology and rest-pose side."""
    mw = arm.matrix_world; bones = arm.data.bones; res = {}
    xs = [ (mw @ b.head_local).x for b in bones ] or [0]; cx = sum(xs) / len(xs)
    fwd_x = arm.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for b in bones:
        n = b.name.lower(); side = ""
        for rx, s in SIDE_RE:
            if re.search(rx, n): side = s; break
        if not side:   # rest-pose fallback: character's own +X is its left in Blender (-Y forward convention)
            d = ((mw @ b.head_local) - mw.translation).dot(fwd_x.normalized())
            side = "L" if d > .03 else "R" if d < -.03 else ""
        base = strip_side(n); seg = ""
        for s, rx in SEG_WORDS:
            if re.search(rx, base): seg = s; break
        res[b.name] = [side, seg]
    # inherit: unclassified children of a classified limb bone take its segment (twist bones, rolls, helpers)
    for b in bones:
        if not res[b.name][1]:
            p = b.parent
            while p and not res[p.name][1]: p = p.parent
            if p and res[p.name][1] not in ("spine",): res[b.name][1] = res[p.name][1]
    # control and helper bones move no skin: they must not pull a hand's centre or a limb's direction away
    if any(b.use_deform for b in bones):
        for b in bones:
            if not b.use_deform and re.match(r"(ctrl|mch|ik|fk|wgt|pole|target|org)[-_. ]", b.name.lower()): res[b.name] = ["", "control"]
    # topology fallback for creatures / unnamed rigs: limb chains hanging off the spine
    for b in bones:
        if res[b.name][1]: continue
        chain = []; p = b
        while p and not res[p.name][1]: chain.append(p); p = p.parent
        root = chain[-1]; depth = chain.index(b) if b in chain else 0
        low = (mw @ root.head_local).z < (mw @ bones[0].head_local).z if bones else False
        kind = ("leg" if low else "arm") if res[b.name][0] else "tail"
        n_ch = len(chain); k = len(chain) - 1 - depth
        if kind == "arm": res[b.name][1] = ["upper", "fore", "hand"][min(2, k * 3 // max(1, n_ch))]
        elif kind == "leg": res[b.name][1] = ["thigh", "shin", "foot"][min(2, k * 3 // max(1, n_ch))]
        else: res[b.name][1] = "tail"
    return res

PAL = {  # hero palette; L = reds/oranges, R = blues/greens; dark near the body, light at the tip
    "upper_L": (.55, 0, 0), "fore_L": (.85, .1, .1), "hand_L": (1, .55, .55), "clav_L": (.40, 0, .05),
    "upper_R": (0, .1, .55), "fore_R": (.1, .3, .95), "hand_R": (.55, .75, 1), "clav_R": (0, .05, .40),
    "thigh_L": (.85, .40, 0), "shin_L": (1, .62, .2), "foot_L": (1, .82, .5),
    "thigh_R": (0, .45, .1), "shin_R": (.3, .8, .3), "foot_R": (.65, .95, .6),
    "wing_L": (.75, .2, .55), "wing_R": (.45, .2, .8), "tail": (.6, .45, .2), "tail_L": (.6, .45, .2), "tail_R": (.6, .45, .2),
    "head": (.85, .75, .6), "spine": (.93, .93, .91), "other": (.52, .52, .52), "other_limb": (.33, .33, .35),
    "other2": (.62, .55, .45), "other2_limb": (.42, .36, .30), "prop": (1, .78, .1)}
PAL.update({k: tuple(v) for k, v in cfg.get("colors", {}).items()})
def mat(k):
    m = bpy.data.materials.get("ACS_" + k) or bpy.data.materials.new("ACS_" + k); m.diffuse_color = tuple(PAL[k]) + (1,); return m
def segkey(side, seg):
    if seg in ("head", "spine", "tail") and seg in PAL and not side: return seg
    k = "%s_%s" % (seg, side or "L"); return k if k in PAL else ("spine" if seg in ("spine", "") else seg if seg in PAL else "spine")

RIG = {}; MESHES = {}; PROPS = []
prop_words = [w.lower() for w in cfg.get("props", [])]
for ci, c in enumerate(cfg["characters"]):
    arm = c["_arm"]; RIG[c["name"]] = rm = classify(arm); hero = c.get("role", "hero") == "hero"
    for k, v in c.get("bone_overrides", {}).items(): rm[k] = v
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == arm or any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers))]
    MESHES[c["name"]] = []
    for o in meshes:
        if o.hide_render and not c.get("include_hidden"): continue
        if any(w in o.name.lower() for w in prop_words): PROPS.append(o); continue
        if any(w.lower() in o.name.lower() for w in c.get("exclude_meshes", [])): o.hide_render = True; continue
        MESHES[c["name"]].append(o); o.data = o.data.copy(); o.data.materials.clear()
        hair = any(w.lower() in o.name.lower() for w in c.get("head_meshes", ["hair", "scalp", "brow", "lash", "beard"]))
        gseg = []
        for g in o.vertex_groups:
            sd = rm.get(g.name); gseg.append(segkey(*sd) if sd else "spine")
        keys = sorted(set(gseg) | {"spine", "head"})
        if not hero: keys = ["other", "other_limb"] if ci % 2 else ["other2", "other2_limb"]
        for k in keys: o.data.materials.append(mat(k))
        if hair: o.data.materials.clear(); o.data.materials.append(mat("head" if hero else keys[0])); continue
        vseg = []
        for v in o.data.vertices:
            best = max(v.groups, key=lambda g: g.weight, default=None)
            vseg.append(gseg[best.group] if best is not None and best.group < len(gseg) else "spine")
        o["acs_vseg"] = json.dumps(vseg) if len(vseg) < 400000 else ""
        for f in o.data.polygons:
            cnt = {}
            for vi in f.vertices: cnt[vseg[vi]] = cnt.get(vseg[vi], 0) + 1
            k = max(cnt, key=cnt.get)
            if hero: f.material_index = keys.index(k) if k in keys else keys.index("spine")
            else: f.material_index = 0 if k in ("spine", "head") else 1
for o in bpy.data.objects:
    if o.type == "MESH" and any(w in o.name.lower() for w in prop_words) and o not in PROPS: PROPS.append(o)
STANDINS = []   # {"name": "ring", "bone": "npc:prop_socket", "shape": "torus|box|cylinder|sphere", "size": [..], "offset": [x,y,z], "rotation_deg": [..]}
for s in cfg.get("prop_standins", []):
    sz = s.get("size", [.05])
    if s.get("shape", "box") == "torus": bpy.ops.mesh.primitive_torus_add(major_radius=sz[0], minor_radius=sz[1] if len(sz) > 1 else sz[0] / 7, major_segments=48, minor_segments=10)
    elif s["shape"] == "cylinder": bpy.ops.mesh.primitive_cylinder_add(radius=sz[0], depth=sz[1] if len(sz) > 1 else sz[0] * 4)
    elif s["shape"] == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(radius=sz[0])
    else: bpy.ops.mesh.primitive_cube_add(size=1); bpy.context.active_object.scale = (sz + sz + sz)[:3]; bpy.ops.object.transform_apply(scale=True)
    o = bpy.context.active_object; o.name = s["name"]
    who, bn = s["bone"].split(":", 1); arm = ARMS[who]; o.parent = arm; o.parent_type = "BONE"; o.parent_bone = bn
    o.matrix_parent_inverse = Matrix.Identity(4); o.location = Vector(s.get("offset", (0, 0, 0))) - Vector((0, arm.data.bones[bn].length, 0))
    o.rotation_euler = [math.radians(v) for v in s.get("rotation_deg", (0, 0, 0))]; PROPS.append(o); STANDINS.append(o)
for o in PROPS: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat("prop")); o.hide_render = False
keep = set(PROPS) | {m for v in MESHES.values() for m in v} | {bpy.data.objects[n] for n in cfg.get("keep_meshes", []) if n in bpy.data.objects}
for o in bpy.data.objects:
    if o.type == "MESH" and o not in keep: o.hide_render = True; o.hide_viewport = True
json.dump({n: {b: v for b, v in m.items()} for n, m in RIG.items()}, open(os.path.join(OUT, "rig_map.json"), "w"), indent=1)
summary = {n: {} for n in RIG}
for n, m in RIG.items():
    for b, (s, g) in m.items(): summary[n]["%s_%s" % (g, s or "C")] = summary[n].get("%s_%s" % (g, s or "C"), 0) + 1
print("RIGMAP", json.dumps(summary)); print("PROPS", [o.name for o in PROPS])
if CMD == "inspect": print("OUT", os.path.join(OUT, "rig_map.json")); sys.exit(0)

# ---------------------------------------------------------------- render setup
sh = sc.display.shading; sc.render.engine = "BLENDER_WORKBENCH"; sh.light = "STUDIO"; sh.color_type = "MATERIAL"
sh.show_cavity = True; sh.show_object_outline = True; sh.xray_alpha = cfg.get("xray_alpha", .45)
r = sc.render; r.resolution_x = r.resolution_y = R; r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.film_transparent = False
if sc.world: sc.world.color = (.18, .2, .24)
r.use_stamp = True; r.use_stamp_note = True; r.stamp_font_size = max(14, R // 32); r.stamp_background = (0, 0, 0, .75)
for k in ("date", "time", "render_time", "frame", "frame_range", "memory", "hostname", "camera", "lens", "scene", "marker", "filename", "sequencer_strip"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
cam = bpy.data.objects.new("ACS_cam", bpy.data.cameras.new("ACS_cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
cam.data.clip_start, cam.data.clip_end = .01, 100

def heroarm(): return cfg["characters"][0]["_arm"]
def frame_basis(arm):
    """character-relative axes: forward, left, up (so view names follow the hero, whatever way it faces)."""
    up = Vector((0, 0, 1)); fw = (arm.matrix_world.to_3x3() @ Vector(cfg.get("forward_axis", (0, -1, 0)))); fw.z = 0
    fw = fw.normalized() if fw.length > 1e-4 else Vector((0, -1, 0)); left = up.cross(fw).normalized()   # Blender characters face -Y; their left is +X = up x forward
    return fw, left, up
VIEWS = {"front": (1, 0, .12), "behind": (-1, 0, .18), "left": (0, 1, .06), "right": (0, -1, .06),
         "front_3q": (.7, .7, .2), "front_3q_r": (.7, -.7, .2), "behind_3q": (-.7, .7, .25), "behind_3q_r": (-.7, -.7, .25),
         "above": (0, 0, 1), "below": (0, 0, -1)}
for k, v in cfg.get("view_dirs", {}).items(): VIEWS[k] = tuple(v)
def bone_point(spec):
    """'Name:bone' or 'Name:@hand_L' (segment centre) -> world point."""
    who, b = spec.split(":", 1); arm = ARMS[who]
    if b.startswith("@"):
        seg, _, side = b[1:].partition("_")
        names = [n for n, (s, g) in RIG[who].items() if g == seg and (not side or s == side)]
        if not names: sys.exit("ERROR: no bones for %s (see rig_map.json)" % spec)
        return sum((arm.matrix_world @ arm.pose.bones[n].head for n in names), Vector()) / len(names)
    if b not in arm.pose.bones: sys.exit("ERROR: bone %s not in %s" % (b, who))
    return arm.matrix_world @ arm.pose.bones[b].head
def place(view, at, scale):
    fw, left, up = frame_basis(heroarm()); a, b, cz = VIEWS[view]
    d = (fw * a + left * b + up * cz)
    if d.length < 1e-4: d = up
    d.normalize(); cam.location = at + d * 6; cam.data.ortho_scale = scale
    upv = fw if abs(d.z) > .95 else up
    m = Matrix.Identity(3); z = d; x = upv.cross(z).normalized(); y = z.cross(x)
    m.col[0], m.col[1], m.col[2] = x, y, z; cam.rotation_euler = m.to_euler()

# ---------------------------------------------------------------- measurement
def evaluated(objs):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world.copy()
        pts = [mw @ v.co for v in me.vertices]; tris = []
        me.calc_loop_triangles(); tris = [tuple(t.vertices) for t in me.loop_triangles]
        out.append((o, pts, tris)); oe.to_mesh_clear()
    return out
def seg_points(entry):
    o, pts, _ = entry; vs = json.loads(o.get("acs_vseg") or "[]")
    if len(vs) != len(pts): return {}
    d = {}
    for i in range(0, len(pts), max(1, int(LIM["sample_every"]))): d.setdefault(vs[i], []).append(pts[i])
    return d
def bvh_of(entries):
    P, T = [], []
    for _, pts, tris in entries:
        off = len(P); P += pts; T += [(a + off, b + off, c + off) for a, b, c in tris]
    return BVHTree.FromPolygons(P, T, all_triangles=True) if T else None
RAYS = [Vector(v).normalized() for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 1), (-1, -1, 1))]
def inside_depth(bvh, p):
    """Depth (cm) of p inside the body, else 0. Inside = the first surface hit is a back face in at least 7 of 8 ray
    directions (robust for layered clothes and open armour, where a nearest-normal test fails). Depth = distance to the
    nearest surface, so a point far from every surface (gap between separate parts) never counts."""
    miss = 0
    for d in RAYS:
        loc, nrm, _, _ = bvh.ray_cast(p + d * 1e-4, d, 2.0)
        if loc is None or nrm.dot(d) <= 0:
            miss += 1
            if miss > 1: return 0          # 7 of 8 can no longer be reached
    hit = bvh.find_nearest(p)
    return hit[3] * 100 if hit and hit[3] is not None and hit[3] < LIM.get("max_depth_m", .15) else 0
# neighbours a segment may touch on the SAME side (keys carry the side, so thigh_L vs thigh_R is checked)
ADJ = {"hand": {"fore", "hand"}, "fore": {"upper", "fore", "hand"}, "upper": {"clav", "upper", "fore"},
       "clav": {"clav", "upper", "spine", "head"}, "thigh": {"thigh", "shin"}, "shin": {"thigh", "shin", "foot"},
       "foot": {"shin", "foot"}, "head": {"head", "clav"}, "spine": {"spine", "clav", "upper", "thigh"}}
ROOT_OK = {"upper": 3.0, "thigh": 3.0, "clav": 3.0, "head": 2.0}   # armpit / groin / neck skin folds: deeper limit vs the torso
def _sd(k): return (k.split("_") + [""])[:2]
def _neighbour(k, x):
    sk, side = _sd(k); sx, sidex = _sd(x)
    if x == k: return True
    if sx not in ADJ.get(sk, set()): return False
    return side == sidex or not side or not sidex
SORTED = {}
def sorted_tris(a, k, ev):
    """triangles that part k of character a may not enter, and torso triangles near its root. Skin never changes part, so this is worked out once per clip run"""
    size = tuple((o.name, len(pts), len(tris)) for o, pts, tris in ev)
    if (a, k, size) in SORTED: return SORTED[(a, k, size)]
    seg = _sd(k)[0]; T, Tr, off, kind = [], [], 0, {}
    for o, opts, tris in ev:
        vs = json.loads(o.get("acs_vseg") or "[]")
        if len(vs) != len(opts): continue
        for x, y, z in tris:
            ks = (vs[x], vs[y], vs[z]); q = kind.get(ks)
            if q is None: q = kind[ks] = 1 if all(not _neighbour(k, i) for i in ks) else 2 if seg in ROOT_OK and all(_sd(i)[0] == "spine" for i in ks) else 0
            if q: (T if q == 1 else Tr).append((x + off, y + off, z + off))
        off += len(opts)
    SORTED[(a, k, size)] = T, Tr; return T, Tr
def measure(f, phase):
    out = []; names = [c["name"] for c in cfg["characters"]]; hero = names[0]
    ev = {n: evaluated(MESHES[n]) for n in names}; segs = {}
    for n in names:
        segs[n] = {}
        for e in ev[n]:
            for k, v in seg_points(e).items(): segs[n].setdefault(k, []).extend(v)
    # 1 any part (limbs, torso, head) inside another character
    for a in names:
        for b in names:
            if a == b: continue
            bv = bvh_of(ev[b])
            if not bv: continue
            for k, pts in segs[a].items():
                if "other" in k: continue
                deep = max(((inside_depth(bv, p), p) for p in pts), default=(0, None), key=lambda t: t[0])
                if deep[0] > LIM["penetration_cm"]: out.append({"kind": "limb_in_body", "who": a, "part": k, "into": b, "value_cm": round(deep[0], 1), "limit_cm": LIM["penetration_cm"], "point": list(deep[1])})
    PTS = {}
    # 2 every part inside the same character (arm in chest, crossed knees, hand in head, foot in shin...)
    for a in names:
        for k, pts in segs[a].items():
            seg = _sd(k)[0]
            if "other" in k: continue
            T, Tr = sorted_tris(a, k, ev[a]); P = [p for o, opts, _ in ev[a] if len(json.loads(o.get("acs_vseg") or "[]")) == len(opts) for p in opts] if a not in PTS else PTS[a]; PTS[a] = P
            for tris_, lim in ((T, LIM["penetration_cm"]), (Tr, ROOT_OK.get(seg, 0))):
                if not tris_: continue
                bv = BVHTree.FromPolygons(P, tris_, all_triangles=True)
                deep = max(((inside_depth(bv, p), p) for p in pts), default=(0, None), key=lambda t: t[0])
                if deep[0] > lim: out.append({"kind": "self_clip", "who": a, "part": k, "into": "own body", "value_cm": round(deep[0], 1), "limit_cm": lim, "point": list(deep[1])})
    # 2b held / placed props inside any body (prop through chest, case through thigh)
    if PROPS:
        pe = evaluated(PROPS); ppts = [p for _, pts, _ in pe for p in pts[::max(1, len(pts) // 400)]]
        for n in names:
            bv = bvh_of(ev[n])
            if not bv or not ppts: continue
            deep = max(((inside_depth(bv, p), p) for p in ppts), default=(0, None), key=lambda t: t[0])
            if deep[0] > LIM["penetration_cm"]: out.append({"kind": "prop_in_body", "who": n, "part": "prop", "into": n, "value_cm": round(deep[0], 1), "limit_cm": LIM["penetration_cm"], "point": list(deep[1])})
    # 3 held prop contact
    for hp in phase.get("held", []):   # {"prop": "cup", "by": "hand_R" or "hands", "frames": [..] optional}
        if hp.get("frames") and f not in hp["frames"]: continue
        po = [o for o in PROPS if hp["prop"].lower() in o.name.lower()]
        if not po: continue
        pe = evaluated(po); ppts = [p for _, pts, _ in pe for p in pts[::max(1, len(pts) // 400)]]
        hands = [k for k in segs[hero] if k.startswith("hand") and (hp.get("by", "hands") in ("hands", "any") or k.endswith(hp["by"].split("_")[-1]))]
        for k in hands:
            hp_ = segs[hero][k]
            if not hp_ or not ppts: continue
            pb_ = bvh_of(pe); g = None
            if pb_:       # to the item's surface, not to its corner points: a plain rod has corners only at its ends
                for a in hp_[::2]:
                    q = pb_.find_nearest(a)
                    if q[0] is not None and (g is None or q[3] < g[0]): g = (q[3], a, q[0])
            if g is None: continue
            if g[0] * 100 > LIM["contact_gap_cm"]: out.append({"kind": "prop_gap", "who": hero, "part": k, "into": hp["prop"], "value_cm": round(g[0] * 100, 1), "limit_cm": LIM["contact_gap_cm"], "point": list((g[1] + g[2]) / 2)})
    # 4 joint bends (from bone directions)
    for n in names:
        arm = ARMS[n]; rm = RIG[n]
        def chain_dir(seg, side):
            bs = [b for b, (s, g) in rm.items() if g == seg and s == side]
            if not bs: return None, None
            pb = [arm.pose.bones[b] for b in bs]; head = min(pb, key=lambda x: len(x.parent_recursive)); tail = max(pb, key=lambda x: len(x.parent_recursive))
            h = arm.matrix_world @ head.head; t = arm.matrix_world @ (tail.tail if seg != "hand" else tail.head)
            if seg == "hand": t = arm.matrix_world @ head.tail
            return (t - h), arm.matrix_world @ head.head
        for side in ("L", "R"):
            for a_, b_, lim, kind in (("upper", "fore", LIM["elbow_bend_deg"], "elbow_bend"), ("fore", "hand", LIM["wrist_bend_deg"], "wrist_bend"), ("thigh", "shin", LIM["knee_bend_deg"], "knee_bend")):
                d1, _ = chain_dir(a_, side); d2, p2 = chain_dir(b_, side)
                if d1 is None or d2 is None or d1.length < 1e-4 or d2.length < 1e-4: continue
                ang = math.degrees(d1.angle(d2))
                if ang > lim: out.append({"kind": kind, "who": n, "part": "%s_%s" % (b_, side), "value_deg": round(ang), "limit_deg": lim, "point": list(p2)})
    # 5 spacing and floor
    if LIM["spacing_cm"] and len(names) > 1:
        pa = [bone_point(names[0] + ":@spine"), bone_point(names[1] + ":@spine")]
        dd = Vector((pa[0].x - pa[1].x, pa[0].y - pa[1].y, 0)).length * 100
        if dd < LIM["spacing_cm"]: out.append({"kind": "too_close", "who": names[0], "part": "body", "into": names[1], "value_cm": round(dd), "limit_cm": LIM["spacing_cm"], "point": list((pa[0] + pa[1]) / 2)})
    if cfg.get("floor_z") is not None:
        for n in names:
            for k, pts in segs[n].items():
                if not k.startswith("foot"): continue
                lo = min(pts, key=lambda p: p.z)
                if (cfg["floor_z"] - lo.z) * 100 > LIM["floor_cm"]: out.append({"kind": "foot_below_floor", "who": n, "part": k, "value_cm": round((cfg["floor_z"] - lo.z) * 100, 1), "limit_cm": LIM["floor_cm"], "point": list(lo)})
    for o in out: o["frame"] = f; o["time_s"] = round(f / FPS, 2); o["phase"] = phase["name"]
    return out
LABEL = {"limb_in_body": "%(part)s INSIDE %(into)s %(value_cm)s cm", "self_clip": "%(part)s INSIDE own body %(value_cm)s cm", "prop_in_body": "PROP INSIDE %(into)s %(value_cm)s cm", "prop_gap": "NO CONTACT: %(part)s to %(into)s gap %(value_cm)s cm",
         "elbow_bend": "ELBOW %(value_deg)s deg > %(limit_deg)s", "wrist_bend": "WRIST BENT %(value_deg)s deg > %(limit_deg)s", "knee_bend": "KNEE %(value_deg)s deg > %(limit_deg)s",
         "too_close": "TOO CLOSE %(value_cm)s cm < %(limit_cm)s", "foot_below_floor": "%(part)s %(value_cm)s cm under floor"}

# ---------------------------------------------------------------- tiling (pure bpy, no PIL inside Blender)
def tile(ims, out, cols):
    rows = (len(ims) + cols - 1) // cols; W = R * cols
    sheet = bpy.data.images.new("ACS_sheet", W, R * rows); px = [0.0] * (W * R * rows * 4)
    for i, p in enumerate(ims):
        im = bpy.data.images.load(p); s = list(im.pixels); cx, cy = i % cols, rows - 1 - i // cols
        for y in range(R):
            d = ((cy * R + y) * W + cx * R) * 4; px[d:d + R * 4] = s[y * R * 4:(y + 1) * R * 4]
        bpy.data.images.remove(im)
    sheet.pixels = px; sheet.filepath_raw = out; sheet.file_format = "JPEG"; sheet.save(); bpy.data.images.remove(sheet)

# ---------------------------------------------------------------- main loop
allf = []; sheets = []; SEEN = {}
for ph in cfg["phases"]:
    rng = None
    acts = ph.get("actions") or {}   # no actions = a static pose: the file's own pose at its current frame
    for who, act in acts.items():
        got = use(ARMS[who], act)
        if who == cfg["characters"][0]["name"] or rng is None: rng = got
    if rng is None: f0 = bpy.context.scene.frame_current; rng = (f0, f0)
    a0, a1 = rng; frames = [a1 if f == "end" else a0 if f == "start" else int(f) for f in ph.get("frames", ["start"])]
    for area in ph.get("areas", cfg.get("areas", [])):
        ims = []; marks = []; cols = sum(2 if v in area.get("xray", []) else 1 for v in area["views"])
        for fi, f in enumerate(frames):
            sc.frame_set(f); bpy.context.view_layer.update()
            if area.get("measure", True) and (ph["name"], f) not in SEEN: SEEN[(ph["name"], f)] = measure(f, ph)   # one measurement per frame, shared by every area
            fnd = SEEN[(ph["name"], f)] if area.get("measure", True) else []
            for x in fnd:
                if x not in allf: allf.append(x)
            pts = [bone_point(s) for s in area["focus"]]; at = sum(pts, Vector()) / len(pts) + Vector(area.get("offset", (0, 0, 0)))
            ci = 0; wide = area.get("scale", 1.0)
            if area.get("fit"):       # frame the focus parts as they are in this frame (first-person arms: body height says nothing)
                fw_, le_, up_ = frame_basis(heroarm()); near = []
                for s_ in area["focus"]:
                    who_, b_ = s_.split(":", 1); seg_, _, sd_ = b_.lstrip("@").partition("_")
                    near += [ARMS[who_].matrix_world @ ARMS[who_].pose.bones[n_].head for n_, (q_, g_) in RIG[who_].items() if g_ == seg_ and q_ == sd_]
                if near: at = Vector([(min(p_[i_] for p_ in near) + max(p_[i_] for p_ in near)) / 2 for i_ in range(3)]); wide = 2.6 * max((p_ - at).length for p_ in near)
            for v in area["views"]:
                place(v, at, wide)
                for xr in ([False, True] if v in area.get("xray", []) else [False]):
                    bpy.context.view_layer.update(); sh.show_xray = xr
                    r.stamp_note_text = "%s | %s f%03d (%.2f s) | %s%s" % (ph["name"], (list(acts.values()) or ["pose"])[0], f, f / FPS, v, " xray" if xr else "")
                    p = os.path.join(TMP, "%s_%s_%04d_%s_%d.png" % (ph["name"], area["name"], f, v, xr)); r.filepath = p; bpy.ops.render.render(write_still=True); ims.append(p)
                    for x in fnd:   # project into this tile; skip if behind camera or off tile
                        c = world_to_camera_view(sc, cam, Vector(x["point"]))
                        if not (0 <= c.x <= 1 and 0 <= c.y <= 1): continue
                        if not xr:   # visible in this solid view? ray from the camera plane to the point
                            pt = Vector(x["point"]); vd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized(); org = pt - vd * 6
                            hit, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), org, vd, distance=6)
                            tol = LIM.get("occlusion_m", .04) + x.get("value_cm", 0) / 100 * (1 if x["kind"] in ("limb_in_body", "self_clip", "prop_in_body", "foot_below_floor") else 0)
                            if hit and (pt - loc).length > tol: continue
                        px_, py_ = ci * R + c.x * R, fi * R + (1 - c.y) * R; rad = R * .09
                        marks.append({"kind": x["kind"], "key": "%s|%s|%s" % (x["kind"], x["who"], x["part"]), "text": (LABEL[x["kind"]] % x).replace("_", " "), "box": [round(px_ - rad), round(py_ - rad), round(px_ + rad), round(py_ + rad)],
                                      "tile": [ci, fi], "frame": f, "auto": True})
                    ci += 1
        o = os.path.join(OUT, "%s_%s.jpg" % (ph["name"], area["name"])); tile(ims, o, cols); sheets.append(o)
        json.dump({"title": "%s - %s" % (ph["name"], area["name"]), "tile_px": R, "cols": cols, "rows": len(frames), "characters": [c["name"] for c in cfg["characters"]], "props": [o.name for o in PROPS], "held": ph.get("held", []), "frames": frames, "marks": marks}, open(o[:-4] + ".marks.json", "w"), indent=1)
        print("SHEET", o, "marks", len(marks))
json.dump({"limits": LIM, "findings": allf}, open(os.path.join(OUT, "findings.json"), "w"), indent=1)
kinds = {}
for x in allf: kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
print("FINDINGS", json.dumps(kinds)); print("OUT", OUT)
