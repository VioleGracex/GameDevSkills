"""Joint check (runs inside Blender): bends every joint of a model through its range, or checks clips frame by frame.

Called by _tools/anatomy_gate.py, never by hand:
  blender -b -P joint_check.py -- model <rig file> <out folder> --body human|arms [--joints spec.json]
  blender -b -P joint_check.py -- clips <approved rig> <out folder> --body human|arms <clip file> [...]

Writes <out>/result.json: {"ok": bool, "fails": [...], "info": [...], "sheets": [...]}.
Directions come from joint positions, never from bone axes. Limits: _reference/JOINT_LIMITS.md and _shared/JointROM.
spec.json (machines, creatures): [{"name": "jaw", "bone": "Jaw", "axis": "x", "min": 0, "max": 35}, ...], axis in the bone's own space.
"""
import bpy, json, math, os, re, sys
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.abspath(__file__))  # skill copy: data in scripts/_shared
DIST = json.load(open(os.path.join(ROOT, "_shared", "JointROM", "joint_rom.json"), encoding="utf-8"))["distances"]
A = sys.argv[sys.argv.index("--") + 1:]
def opt(name, default=None):
    if name in A:
        i = A.index(name); v = A[i + 1]; del A[i:i + 2]; return v
    return default
BODY, JOINTS = opt("--body", "human"), opt("--joints")
ANIMAL = BODY not in ("human", "arms")  # human bend limits say nothing about a paw or a hoof (they crashed the check on a bear, 30 Dec)
MODE, RIGFILE, OUT = A[0], A[1], A[2]
os.makedirs(OUT, exist_ok=True)
fails, info, sheets = [], [], []
def fail(m):
    if m not in fails: fails.append(m); print("JOINT-FAIL", m)

# ------------------------------------------------------------------ loading and bone roles
def load(path):
    had, ext = set(bpy.data.objects), path.lower().rsplit(".", 1)[-1]
    if ext == "blend":
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects, dst.actions = list(src.objects), list(src.actions)
        for o in dst.objects:
            if o: bpy.context.scene.collection.objects.link(o)
    elif ext == "fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext in ("glb", "gltf"): bpy.ops.import_scene.gltf(filepath=path)
    else: raise SystemExit("cannot read ." + ext)
    return [o for o in bpy.data.objects if o not in had]

def skinned(objs):
    """(armature, its skinned meshes): the armature that really moves a mesh, else the biggest one"""
    best = (None, [])
    for a in [o for o in objs if o.type == "ARMATURE"]:
        ms = [m for m in objs if m.type == "MESH" and any(x.type == "ARMATURE" and x.object == a for x in m.modifiers)]
        if best[0] is None or (sum(len(m.data.vertices) for m in ms), len(a.data.bones)) > \
                (sum(len(m.data.vertices) for m in best[1]), len(best[0].data.bones)):
            best = (a, ms)
    return best

ROLE = [("thumb", r"thumb|finger0"), ("index", r"index|finger1"), ("middle", r"middle|finger2"), ("ring", r"ring|finger3"),
        ("pinky", r"pinky|little|finger4"), ("lowerarm", r"lowerarm|forearm|armlower|elbow"), ("upperarm", r"upperarm|armupper|shoulder_?arm|^arm$"),
        ("hand", r"^hand|^wrist|hand$"), ("clavicle", r"clavicle|collar|shoulder"), ("calf", r"calf|lowerleg|shin|leglower|knee"),
        ("thigh", r"thigh|upperleg|upleg|legupper"), ("toe", r"toe|ball"), ("foot", r"foot|ankle"),
        ("neck", r"neck"), ("head", r"^head$"), ("pelvis", r"pelvis|hips"), ("spine", r"spine|chest|torso|abdomen")]
def split_side(name):
    n = re.sub(r"^(bip\d*|mixamorig|def|org|rig|b|bn|jnt)[\s_:.\-]+", "", name.strip(), flags=re.I)
    side = None
    m = re.search(r"(^|[\s_.\-])(l|r|left|right)([\s_.\-]|$)", n, re.I)
    if m:
        side = m.group(2)[0].lower(); n = n[:m.start()] + "_" + n[m.end():]
    else:
        m = re.match(r"(left|right)", n, re.I) or re.search(r"(Left|Right)$", n)
        if m: side = m.group(1)[0].lower(); n = n.replace(m.group(0), "", 1)
    return re.sub(r"[\s_.\-]+", "", n).lower(), side

def roles(arm):
    r = {}
    for b in arm.data.bones:
        n, s = split_side(b.name)
        if re.search(r"twist|ik|pole|target|ctrl|socket|attach|weapon|nub|metacarpal|corrective|helper|_end$|end$", n): continue
        for role, rx in ROLE:
            if re.search(rx, n):
                if role in ("spine", "neck", "head", "pelvis"):
                    if not s: r.setdefault((role, ""), []).append(b.name)
                elif s: r.setdefault((role, s), []).append(b.name)
                break
    depth = lambda n: len(arm.data.bones[n].parent_recursive)
    for k in r: r[k].sort(key=depth)
    # rigs that name the upper arm or the shin plainly ("LeftArm", "LeftLeg")
    for s in "lr":
        for role, plain, child in (("upperarm", "arm", "lowerarm"), ("calf", "leg", "foot")):
            if (role, s) not in r:
                c = [b.name for b in arm.data.bones if split_side(b.name) == (plain, s)]
                if c: r[(role, s)] = c
    return r

NEED = {"human": [("pelvis", ""), ("spine", ""), ("neck", ""), ("head", "")] + [(x, s) for s in "lr" for x in
                  ("upperarm", "lowerarm", "hand", "thigh", "calf", "foot")],
        "arms": [(x, s) for s in "lr" for x in ("lowerarm", "hand")]}
FINGERS = ("index", "middle", "ring", "pinky")

def rest_box(m):
    """corners of a mesh at rest, from its points: right after a centimetre FBX import m.bound_box is stale and read a
    1.77 m person as 0.58 m, so every stretch looked three times too long (BallastTrial, 22 Dec, person approved)"""
    co = np.empty(len(m.data.vertices) * 3, np.float32); m.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    if not len(co): return []
    a, b = co.min(0), co.max(0)
    return [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]

class Rig:
    def __init__(s, arm, meshes):
        s.arm, s.meshes, s.W = arm, meshes, arm.matrix_world.copy()
        s.r = roles(arm)
        s.rest = {b.name: s.W @ b.head_local for b in arm.data.bones}
        s.tail = {b.name: s.W @ b.tail_local for b in arm.data.bones}
        z = [c for m in meshes for c in (m.matrix_world @ Vector(v) for v in rest_box(m))] or list(s.rest.values())
        s.height = max(1e-4, max(v.z for v in z) - min(v.z for v in z))
        s.size = max(s.height, max(v.x for v in z) - min(v.x for v in z), max(v.y for v in z) - min(v.y for v in z))
        s.fwd = s.right = None
    def b(s, role, side=""):
        v = s.r.get((role, side)); return v[0] if v else None
    def next(s, role, side):
        """where the limb that starts at this joint ends"""
        chain = {"upperarm": "lowerarm", "lowerarm": "hand", "thigh": "calf", "calf": "foot", "foot": "toe"}
        n = s.b(chain[role], side) if role in chain else None
        if n: return s.rest[n]
        if role == "hand":
            k = [s.rest[s.b(f, side)] for f in FINGERS if s.b(f, side)]
            if k: return sum(k, Vector()) / len(k)
        return s.tail[s.b(role, side)]
    def dir(s, role, side): return (s.next(role, side) - s.rest[s.b(role, side)]).normalized()
    def facing(s):
        up = Vector((0, 0, 1)); w = "thigh" if BODY == "human" else "hand"
        d = s.rest[s.b(w, "r")] - s.rest[s.b(w, "l")]; d.z = 0
        if d.length < 1e-5: return fail("left and right %s bones are in the same place" % w)
        s.right = d.normalized(); s.fwd = up.cross(s.right).normalized()
        toes = [s.next("foot", x) - s.rest[s.b("foot", x)] for x in "lr" if s.b("foot", x)] if BODY == "human" else \
               [s.next("hand", x) - s.rest[s.b("lowerarm", x)] for x in "lr"]
        t = sum(toes, Vector()); t.z = 0
        if BODY == "human" and t.length > 1e-5 and t.normalized().dot(s.fwd) < 0.3:
            fail("the feet point %s while the left/right bone names say the front is the other way: sides are swapped or the model faces wrong"
                 % ("backwards" if t.dot(s.fwd) < 0 else "sideways"))
    def flex_axis(s, role, side):
        """turning the next bone about this axis bends the joint the human way"""
        up, lo = (("upperarm", "lowerarm") if role == "lowerarm" else ("thigh", "calf"))
        want = s.fwd if role == "lowerarm" else -s.fwd
        d = s.dir(lo, side)
        if role == "lowerarm" and BODY == "arms": want = Vector((0, 0, 1))
        if s.b(up, side):
            a = s.dir(up, side).cross(d)
            if a.length > 0.05:  # the rest pose is already bent: that is the hinge plane
                return a.normalized(), math.degrees(math.asin(min(1, a.length))) * (1 if a.normalized().cross(d).dot(want) > -0.2 else -1)
        return d.cross(want).normalized(), 0.0
    def hand_axes(s, side):
        a, b = s.b("index", side), s.b("pinky", side) or s.b("ring", side)
        d = s.dir("hand", side)
        across = (s.rest[a] - s.rest[b]) if a and b else (s.fwd - d * s.fwd.dot(d))
        across = (across - d * across.dot(d)).normalized()
        # palm side: where the fingers already curl, else where the thumb lies
        palm = d.cross(across); curl = Vector()
        for f in FINGERS:
            c = s.r.get((f, side), [])
            if len(c) >= 3: curl += (s.rest[c[2]] - s.rest[c[1]]).normalized() - (s.rest[c[1]] - s.rest[c[0]]).normalized()
        if curl.length < 0.1 and s.b("thumb", side):
            curl = s.rest[s.r[("thumb", side)][-1]] - s.rest[a or s.b("hand", side)]; curl -= across * curl.dot(across) + d * curl.dot(d)
        if curl.dot(palm) < 0: palm = -palm
        return d, across, palm, d.cross(palm).normalized()  # last: turns the fingers into the palm

# ------------------------------------------------------------------ posing
def clear(rig):
    for p in rig.arm.pose.bones: p.matrix_basis = Matrix()
    bpy.context.view_layer.update()
def turn(rig, bone, axis, deg):
    """rotate a bone about its own joint, axis in world space as the bone stands now"""
    p = rig.arm.pose.bones[bone]
    h = rig.W @ p.head
    M = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h)
    p.matrix = rig.W.inverted() @ M @ rig.W @ p.matrix
    bpy.context.view_layer.update()
def aim(rig, role, side, target, k):
    d = rig.dir(role, side); ax = d.cross(target)
    if ax.length > 1e-4: turn(rig, rig.b(role, side), ax.normalized(), math.degrees(d.angle(target)) * k)

def girdle_share(elev):
    """collarbone lift (degrees) for an arm raised elev degrees from hanging: scapulohumeral rhythm.
    The first 30 degrees are the shoulder joint alone; above that about one third comes from the shoulder girdle
    (clavicle and blade), so the collarbone rises about 30 degrees by full overhead. An arm raised by the upper-arm bone
    alone is what makes the shoulder look dislocated (person, 16 Dec)."""
    return max(0.0, min(30.0, (elev - 30.0) * 0.2))

def arm_to(rig, s, target, k):
    """raise or lower an arm the human way: the collarbone first, by its share, then the upper arm onto the target"""
    U = Vector((0, 0, 1)); d0 = rig.dir("upperarm", s); ax = d0.cross(target)
    want = (Matrix.Rotation(d0.angle(target) * k, 3, ax.normalized()) @ d0) if ax.length > 1e-4 else d0
    elev = math.degrees((-U).angle(want)); cl = rig.b("clavicle", s)
    if cl:
        cd = (rig.rest[rig.b("upperarm", s)] - rig.rest[cl]); cd.z = 0
        if cd.length > 1e-6:
            cd = cd.normalized()
            turn(rig, cl, cd.cross(U).normalized(), girdle_share(elev))  # lifts the outer end
            fwd = max(0.0, want.dot(rig.fwd))  # reaching forward also slides the blade round the ribs
            turn(rig, cl, cd.cross(rig.fwd).normalized(), min(10.0, girdle_share(elev) * 0.35 * fwd))
    P = rig.arm.pose.bones; ua = rig.b("upperarm", s); lo = rig.b("lowerarm", s)
    now = ((rig.W @ P[lo].head) - (rig.W @ P[ua].head)).normalized()
    a = now.cross(want)
    if a.length > 1e-4: turn(rig, ua, a.normalized(), math.degrees(now.angle(want)))

def movements(rig):
    """(name, joint bones to look at, function(k) that poses k = 0.5 or 1)"""
    U, out, sides = Vector((0, 0, 1)), [], "lr"
    side_out = lambda s: rig.right if s == "r" else -rig.right
    def both(name, role, fn): out.append((name, [rig.b(role, s) for s in sides if rig.b(role, s)], lambda k: [fn(s, k) for s in sides if rig.b(role, s)]))
    if BODY == "human":
        a15 = math.radians(12)
        both("shoulder_down", "upperarm", lambda s, k: arm_to(rig, s, -U * math.cos(a15) + side_out(s) * math.sin(a15), k))
        both("shoulder_forward", "upperarm", lambda s, k: arm_to(rig, s, (rig.fwd + side_out(s) * 0.15).normalized(), k))
        both("shoulder_side", "upperarm", lambda s, k: arm_to(rig, s, side_out(s), k))
        both("shoulder_up", "upperarm", lambda s, k: arm_to(rig, s, (U + side_out(s) * 0.6).normalized(), k))
        both("shoulder_overhead", "upperarm", lambda s, k: arm_to(rig, s, (U + side_out(s) * 0.18 + rig.fwd * 0.08).normalized(), k))
        both("hip_forward", "thigh", lambda s, k: turn(rig, rig.b("thigh", s), rig.right, 95 * k))
        both("hip_back", "thigh", lambda s, k: turn(rig, rig.b("thigh", s), rig.right, -20 * k))
        both("hip_side", "thigh", lambda s, k: turn(rig, rig.b("thigh", s), rig.fwd, (-35 if s == "r" else 35) * k))
        both("knee_bend", "calf", lambda s, k: turn(rig, rig.b("calf", s), rig.flex_axis("calf", s)[0], 135 * k))
        both("ankle_up", "foot", lambda s, k: turn(rig, rig.b("foot", s), rig.right, 20 * k))
        both("ankle_down", "foot", lambda s, k: turn(rig, rig.b("foot", s), rig.right, -45 * k))
        sp = rig.r[("spine", "")][:3]
        def spine(ax, deg): return lambda k: [turn(rig, b, ax, deg * k) for b in sp]
        out.append(("spine_bend", sp, spine(rig.right, -20))); out.append(("spine_twist", sp, spine(U, 15)))
        nk, hd = rig.b("neck"), rig.b("head")
        out.append(("neck_head_down", [nk, hd], lambda k: (turn(rig, nk, rig.right, -20 * k), turn(rig, hd, rig.right, -20 * k))))
        out.append(("neck_head_back", [nk, hd], lambda k: (turn(rig, nk, rig.right, 25 * k), turn(rig, hd, rig.right, 25 * k))))
        out.append(("head_turn", [nk, hd], lambda k: (turn(rig, nk, U, 25 * k), turn(rig, hd, U, 45 * k))))
    if rig.b("upperarm", "l") or BODY == "human":
        both("elbow_bend", "lowerarm", lambda s, k: turn(rig, rig.b("lowerarm", s), rig.flex_axis("lowerarm", s)[0], 135 * k))
    both("forearm_roll", "lowerarm", lambda s, k: turn(rig, rig.b("lowerarm", s), rig.dir("lowerarm", s), 20 * k))
    both("wrist_to_palm", "hand", lambda s, k: turn(rig, rig.b("hand", s), rig.hand_axes(s)[3], 65 * k))
    both("wrist_back", "hand", lambda s, k: turn(rig, rig.b("hand", s), rig.hand_axes(s)[3], -60 * k))
    both("wrist_sideways", "hand", lambda s, k: turn(rig, rig.b("hand", s), rig.hand_axes(s)[2], 25 * k))
    both("wrist_twist", "hand", lambda s, k: turn(rig, rig.b("hand", s), rig.dir("hand", s), 35 * k))
    def fist(s, k):
        ax0 = rig.hand_axes(s)[3]
        for f in FINGERS:
            for b, deg in zip(rig.r.get((f, s), []), (80, 95, 65)): turn(rig, b, ax0, deg * k)
    if any(rig.b(f, s) for f in FINGERS for s in sides): both("fist", "hand", fist)
    return out

def spec_movements(rig):
    out = []
    for j in json.load(open(JOINTS, encoding="utf-8")):
        if j["bone"] not in rig.rest: fail("joint list names a bone the rig does not have: " + j["bone"]); continue
        ax = (rig.W.to_3x3() @ rig.arm.data.bones[j["bone"]].matrix_local.to_3x3() @ Vector({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[j["axis"].lower()])).normalized()
        for end in ("min", "max"):
            if abs(j[end]) > 0.5:
                out.append(("%s_%s" % (j["name"], end), [j["bone"]], lambda k, b=j["bone"], a=ax, d=j[end]: turn(rig, b, a, d * k)))
    return out

# ------------------------------------------------------------------ measuring the skin
class Skin:
    """every skinned vertex of the model in world space, plus its edges"""
    def __init__(s, rig):
        s.rig, ed, base, loose, names = rig, [], 0, 0, set(b.name for b in rig.arm.data.bones if b.use_deform)
        for m in rig.meshes:
            e = np.empty(len(m.data.edges) * 2, np.int64); m.data.edges.foreach_get("vertices", e); ed.append(e.reshape(-1, 2) + base)
            ids = {g.index for g in m.vertex_groups if g.name in names}
            loose += sum(1 for v in m.data.vertices if sum(g.weight for g in v.groups if g.group in ids) < 0.01)
            base += len(m.data.vertices)
        s.edges, s.loose = np.vstack(ed), loose
        s.rest = s.read(); s.len0 = np.linalg.norm(s.rest[s.edges[:, 0]] - s.rest[s.edges[:, 1]], axis=1)
    def read(s):
        dg, out = bpy.context.evaluated_depsgraph_get(), []
        for m in s.rig.meshes:
            ev = m.evaluated_get(dg); me = ev.to_mesh(); n = len(m.data.vertices)
            if len(me.vertices) != n: raise SystemExit("mesh %s changes its vertex count: apply its modifiers first" % m.name)
            co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); ev.to_mesh_clear()
            M = np.array(m.matrix_world); out.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        return np.vstack(out)

def limb_radius(rig, skin, bone, axis, above_only=False, other=None):
    """(mean radius, how far the joint sits from the middle) of the skin ring round a joint at rest.
    above_only (ankle): measure the shin ring just above the joint; a ring centred on the ankle also cuts the
    instep and heel, whose forward bulge put real ankles 72-78% 'off the middle' (SodiumSwell, 14 Dec, person approved)."""
    c = np.array(rig.rest[bone]); d = np.array(axis); v = skin.rest - c
    along = v @ d; off = v - np.outer(along, d); rad = np.linalg.norm(off, axis=1)
    band = ((along < 0) & (along > -rig.size * 0.024)) if above_only else (np.abs(along) < rig.size * 0.012)
    near = band & (rad < rig.size * 0.09)
    if other is not None:  # paired limb (knee/ankle beside its twin): keep only skin closer to this limb's axis than the twin's,
        v2 = skin.rest - np.array(other); off2 = v2 - np.outer(v2 @ d, d)  # or close-standing feet put the other leg in the ring
        near &= rad < np.linalg.norm(off2, axis=1)  # (false 'joint near skin' on 4 RollForRealms bodies, 16 Dec, person approved)
    if near.sum() < 6: return None, None
    mid = (off[near].max(0) + off[near].min(0)) / 2
    return float(np.linalg.norm(off[near] - mid, axis=1).mean()), float(np.linalg.norm(mid))

def joint_pairs(rig):
    p = []
    for s in "lr":
        for a, b in (("upperarm", "lowerarm"), ("lowerarm", "hand"), ("thigh", "calf"), ("calf", "foot")):
            if rig.b(a, s) and rig.b(b, s): p.append((rig.b(a, s), rig.b(b, s)))
        k = [rig.b(f, s) for f in FINGERS if rig.b(f, s)]
        p += [(rig.b("hand", s), x) for x in k if rig.b("hand", s)] + list(zip(k, k[1:]))
        for f in FINGERS + ("thumb",): c = rig.r.get((f, s), []); p += list(zip(c, c[1:]))
    sp = rig.r.get(("spine", ""), []) + [x for x in (rig.b("neck"), rig.b("head")) if x]
    return p + list(zip(sp, sp[1:]))

def shoulder_girdle(rig):
    """the arm needs a collarbone to rise past 90 degrees, and the upper-arm bone may not own the back or chest skin:
    weights that reach over the shoulder blade drag the back into a bulge and look dislocated when the arm lifts"""
    for s in "lr":
        cl, ua = rig.b("clavicle", s), rig.b("upperarm", s)
        if not cl:
            fail("no clavicle (collarbone) bone on the %s: an arm cannot rise past 90 degrees without a dislocated shoulder. Use a rig with clavicles" % s); continue
        J = rig.rest[ua]; clen = (J - rig.rest[cl]).length; out = rig.right if s == "r" else -rig.right
        names = {b.name for b in rig.arm.data.bones if b.name == ua or any(p.name == ua for p in b.parent_recursive)}
        worst, where = 0.0, ""
        for m in rig.meshes:
            gi = {x.index: x.name for x in m.vertex_groups}; M = m.matrix_world
            for v in m.data.vertices:
                tot = sum(x.weight for x in v.groups)
                if tot <= 0 or sum(x.weight for x in v.groups if gi.get(x.group) in names) / tot < 0.5: continue
                p = M @ v.co; d = (J - p).dot(out)
                if d > worst: worst, where = d, "back (shoulder blade)" if (p - J).dot(rig.fwd) < 0 else "chest"
        pct = 100 * worst / max(1e-6, clen)
        info.append("upperarm %s owns skin %.0f%% of the collarbone length inside the shoulder joint (%s)" % (s, pct, where or "-"))
        if pct > 25:
            fail("upperarm %s owns the %s skin %.0f%% of the collarbone length inside the shoulder joint (limit 25%%): raising the arm drags the %s and the "
                 "shoulder looks dislocated. Move those weights to the clavicle and upper spine, smooth them, and check shoulder_up/overhead from the back"
                 % (s, where, pct, where))

def check_model():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm, meshes = skinned(load(RIGFILE))
    if not arm or not meshes: return fail("no skinned mesh with an armature in this file")
    if arm.animation_data: arm.animation_data_clear()
    arm.data.pose_position = "POSE"
    for p in arm.pose.bones:
        for c in list(p.constraints): p.constraints.remove(c)
    for m in meshes:
        for x in list(m.modifiers):
            if x.type != "ARMATURE": m.modifiers.remove(x)
        if m.data.shape_keys: m.shape_key_clear()
    rig = Rig(arm, meshes); clear(rig); skin = Skin(rig)
    info.append("%d bones, %d vertices, %.3f units tall" % (len(arm.data.bones), len(skin.rest), rig.height))
    if skin.loose: fail("%d vertices follow no bone: they stay behind when the body moves" % skin.loose)
    if BODY in NEED:
        miss = ["%s %s" % (r, s) for r, s in NEED[BODY] if not rig.b(r, s)]
        if miss: return fail("cannot find these joints by name: " + ", ".join(miss))
        if not all(rig.b(f, s) for f in FINGERS for s in "lr"): fail("the hands have no separate finger joints (index, middle, ring, pinky)")
        rig.facing()
        if rig.fwd is None: return
        if BODY == "human":
            shoulder_girdle(rig)
            for s in "lr":
                for role, name in (("lowerarm", "elbow"), ("calf", "knee")):
                    bend = rig.flex_axis(role, s)[1]
                    if bend < -8: fail("%s %s is bent backwards by %.0f degrees in the rest pose" % (name, s, -bend))
            for a, b in (("upperarm", "lowerarm"), ("lowerarm", "hand"), ("thigh", "calf"), ("calf", "foot")):
                L = [(rig.rest[rig.b(b, s)] - rig.rest[rig.b(a, s)]).length for s in "lr"]
                if max(L) > min(L) * 1.05: fail("left and right %s differ in length by %.0f%%" % (a, (max(L) / min(L) - 1) * 100))
        for s in "lr":
            for role in ("lowerarm", "hand", "calf", "foot"):
                if not rig.b(role, s) or (BODY == "arms" and role == "lowerarm"): continue
                ax = rig.dir({"lowerarm": "lowerarm", "hand": "lowerarm", "calf": "calf", "foot": "calf"}[role], s)
                twin = rig.b(role, "r" if s == "l" else "l") if role in ("calf", "foot") else None  # legs only: arms hang apart
                rad, off = limb_radius(rig, skin, rig.b(role, s), ax, above_only=(role == "foot"), other=rig.rest[twin] if twin else None)
                if rad is None: info.append("no skin ring found at %s %s" % (role, s)); continue
                info.append("%s %s: joint is %.0f%% of the limb radius off its middle" % (role, s, 100 * off / rad))
                if off > rad * 0.7: fail("%s %s: the joint sits near or outside the skin (%.0f%% of the radius off the middle)" % (role, s, 100 * off / rad))
        moves = movements(rig)
    else:
        if not JOINTS: return fail("a machine or creature needs --joints <spec.json> listing every joint that moves")
        moves = spec_movements(rig)
    pairs = joint_pairs(rig); d0 = {p: (rig.rest[p[0]] - rig.rest[p[1]]).length for p in pairs}
    mm = rig.height / 1700.0 if BODY == "human" else rig.size / 700.0  # one millimetre on a person-sized body, whatever the file's units
    cam = Camera(rig)
    for name, bones, fn in moves:
        shots = []
        for k in (0.5, 1.0):
            clear(rig); fn(k); co = skin.read(); P = rig.arm.pose.bones
            for p in pairs:
                d = (rig.W @ P[p[0]].head - rig.W @ P[p[1]].head).length; lim = max(DIST["joint_drift_mm"] * mm, d0[p] * DIST["joint_drift_pct"] / 100)
                if abs(d - d0[p]) > lim: fail("%s: %s and %s move apart by %.1f%%" % (name, p[0], p[1], 100 * abs(d - d0[p]) / max(d0[p], 1e-6)))
            ln = np.linalg.norm(co[skin.edges[:, 0]] - co[skin.edges[:, 1]], axis=1); grow = ln - skin.len0
            torn = int(((ln > skin.len0 * 4) & (grow > 40 * mm)).sum()); worst = float(grow.max() / mm) if len(grow) else 0
            info.append("%s %d%%: longest skin stretch %.0f mm, %d torn edges" % (name, k * 100, worst, torn))
            if worst > 160 or torn > max(6, len(ln) * 0.002): fail("%s at %d%%: the skin tears or spikes (%d edges, worst %.0f mm)" % (name, k * 100, torn, worst))
            # the joint must keep its thickness: skin near it may not collapse onto the bone
            for b in bones:
                r0 = np.linalg.norm(skin.rest - np.array(rig.rest[b]), axis=1); near = r0 < np.partition(r0, min(40, len(r0) - 1))[min(40, len(r0) - 1)] * 1.5
                r1 = np.linalg.norm(co[near] - np.array(rig.W @ P[b].head), axis=1); q = float(np.median(r1) / max(1e-6, np.median(r0[near])))
                if q < 0.55 or q > 1.9: fail("%s at %d%%: the skin at %s %s (%.0f%% of its thickness)" % (name, k * 100, b, "collapses" if q < 1 else "bulges away", q * 100))
            shots += cam.four([rig.W @ P[b].head for b in bones], wide=name.startswith(("hip", "spine", "shoulder", "knee")), low=name.startswith("ankle"))
        clear(rig); sheets.append(cam.sheet(name, shots))
    if not moves: fail("nothing was moved")

# ------------------------------------------------------------------ pictures
class Camera:
    S = 480
    def __init__(s, rig):
        sc = bpy.context.scene; s.rig = rig; sc.render.engine = "BLENDER_WORKBENCH"
        sc.render.resolution_x = sc.render.resolution_y = s.S; sc.render.image_settings.file_format = "PNG"
        sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.72, 0.6, 0.52); sh.show_cavity = True
        sc.world = sc.world or bpy.data.worlds.new("w"); sh.background_type = "VIEWPORT"; sh.background_color = (0.16, 0.18, 0.21)
        c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.clip_start = 1e-4; c.clip_end = rig.size * 20
        s.cam = bpy.data.objects.new("c", c); sc.collection.objects.link(s.cam); sc.camera = s.cam
        for o in bpy.data.objects:
            if o.type == "MESH" and o not in rig.meshes or o.type == "ARMATURE": o.hide_render = True
    def four(s, pts, wide, low=False):
        f = s.rig.fwd or Vector((0, -1, 0)); r = s.rig.right or Vector((1, 0, 0)); U = Vector((0, 0, 1)); out = []
        mid = sum(pts, Vector()) / len(pts); span = max([(a - b).length for a in pts for b in pts] + [0])
        one = len(pts) == 2 and not wide and span > s.rig.size * 0.35  # hands far apart: look at one
        if one: mid, span = pts[1], 0
        for d, up in ((f, U), (r, U), (-f, U), (-U if low else U, f)):  # ankles are seen from below
            s.cam.data.ortho_scale = max(span * 1.25, s.rig.size * (0.75 if wide else 0.3 if BODY != "arms" else 0.45))
            z = d.normalized(); x = up.cross(z).normalized(); y = z.cross(x)
            s.cam.matrix_world = Matrix.Translation(mid + z * s.rig.size * 5) @ Matrix((x, y, z)).transposed().to_4x4()
            p = os.path.join(OUT, "_t.png"); bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(p, check_existing=False); a = np.empty(s.S * s.S * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
            out.append(a.reshape(s.S, s.S, 4))
        return out
    def sheet(s, name, shots):
        """top row half range, bottom row full range; front, right side, back, above"""
        full = np.vstack([np.hstack(shots[4:]), np.hstack(shots[:4])]); h, w = full.shape[:2]
        im = bpy.data.images.new(name, w, h); im.pixels.foreach_set(full.ravel()); im.file_format = "JPEG"
        p = os.path.join(OUT, name + ".jpg"); im.filepath_raw = p; im.save(); bpy.data.images.remove(im)
        if os.path.exists(os.path.join(OUT, "_t.png")): os.remove(os.path.join(OUT, "_t.png"))
        return os.path.basename(p)

# ------------------------------------------------------------------ clips
# Per-axis limits (flex/ext, abd/add, signed rotation) from _shared/JointROM/joint_rom.json "body", sourced there.
# Replaced the isotropic swing cones (19 Dec ROM audit): a 110 cone let a thigh extend 105 back (clinical 30).
sys.path.insert(0, os.path.join(ROOT, "_shared", "JointROM")); import body_rom
JOINT_OF = {"upperarm": "shoulder", "lowerarm": "elbow", "hand": "wrist", "thigh": "hip", "calf": "knee", "foot": "ankle",
            "clavicle": "clavicle", "head": "cervical", "spine": "thoracolumbar"}
ALLV = [] if os.environ.get("JOINT_ALL") == "1" else None  # every frame's faults (for automatic clip fixers)
CANON = {}
if os.environ.get("CLIP_REST"):
    _b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.environ["CLIP_REST"], automatic_bone_orientation=False)
    _n = [o for o in bpy.data.objects if o not in _b]; _a = next((o for o in _n if o.type == 'ARMATURE'), None)
    if _a: CANON = {b.name: (_a.matrix_world.to_3x3().normalized() @ b.matrix_local.to_3x3()).normalized() for b in _a.data.bones}
    for _o in _n: bpy.data.objects.remove(_o)
_CP = body_rom.COUP
SPD = _CP["joint_speed"]["params"]; SC = _CP["self_contact"]["params"]
GND = _CP["ground_contact_all"]["params"]["below_floor_cm"] / 100.0; FLT = _CP["ground_contact_all"]["params"].get("float_cm", 3) / 100.0  # metres in the approved rig's scale (height 1.75 m)
SWING = JOINT_OF  # roles that are judged (kept name: older code tests `role in SWING`)

# ------------------------------------------------------------------ body fit (a clip made for another build: male/female, slim/broad)
class BodyFit:
    """the approved body's skin, cut into height slices, without the arms. Tells whether a point is inside the body."""
    def __init__(s, base):
        s.base = base; armb = {n for (role, _), ns in base.r.items() if role in ("upperarm", "lowerarm", "hand", "clavicle") + FINGERS + ("thumb",) for n in ns}
        names = set(); pts = []
        for m in base.meshes:
            gi = {g.index: g.name for g in m.vertex_groups}; M = m.matrix_world
            for v in m.data.vertices:
                w = max(v.groups, key=lambda g: g.weight, default=None)
                bn = gi.get(w.group) if w else None
                if bn is None: continue
                # a vertex follows the arm if its main bone is an arm bone or a child of one
                b = base.arm.data.bones.get(bn); arm = False
                while b is not None:
                    # hanging cape and cloak cloth is not body: it made a 34 cm wide pair of legs 77 cm wide, so sound walks failed
                    # the knee and hand-in-hips rules (CoalPotFrozenRidge, 22 Dec, person approved)
                    if b.name in armb or re.match(r"(cape|cloak)([_.\- ]|\d|$)", b.name, re.I): arm = True; break
                    b = b.parent
                if not arm: pts.append(M @ v.co)
        s.ok = len(pts) > 200
        if not s.ok: return
        s.pel = base.rest[base.b("pelvis")]; s.R, s.F = base.right, base.fwd
        P = np.array([[(p - s.pel).dot(s.R), (p - s.pel).dot(s.F), p.z] for p in pts]); s.P = P
        s.z0, s.z1 = P[:, 2].min(), P[:, 2].max(); s.n = 40; s.bin = (P[:, 2] - s.z0) / max(1e-6, s.z1 - s.z0) * s.n
        s.crotch = min((base.rest[base.b("thigh", x)].z for x in "lr"))  - base.height * 0.03
    def width(s, z0, z1):
        k = (s.P[:, 2] > z0) & (s.P[:, 2] < z1); return float(np.ptp(s.P[k, 0])) if k.sum() > 10 else 0.0
    def depth_inside(s, q):
        """how deep a point (right, fwd, z) sits inside the skin, as a share of the radius there (0 = outside)"""
        b = int((q[2] - s.z0) / max(1e-6, s.z1 - s.z0) * s.n)
        if b < 0 or b >= s.n: return 0.0
        k = np.abs(s.bin - (b + 0.5)) < 1.0; S = s.P[k, :2]
        if len(S) < 12: return 0.0
        if q[2] < s.crotch:  # below the crotch: two legs, use the leg on the point's side
            S = S[np.sign(S[:, 0] + 1e-9) == (1 if q[0] >= 0 else -1)]
            if len(S) < 8: return 0.0
        c = (S.max(0) + S.min(0)) / 2; d = np.array(q[:2]) - c; r = np.linalg.norm(d)
        a = np.arctan2(S[:, 1] - c[1], S[:, 0] - c[0]); qa = math.atan2(d[1], d[0])
        sec = np.abs((a - qa + math.pi) % (2 * math.pi) - math.pi) < math.radians(18)
        if sec.sum() < 3: return 0.0
        edge = np.linalg.norm(S[sec] - c, axis=1).max()
        return max(0.0, 1 - r / max(1e-6, edge))

def check_clips(files):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm, meshes = skinned(load(RIGFILE))
    if not arm: return fail("the approved rig has no armature")
    base = Rig(arm, meshes)
    if BODY in NEED:
        if any(not base.b(*n) for n in NEED[BODY]): return fail("the approved rig is missing joints: run the model check first")
        base.facing()
    tw = any("twist" in b.name.lower() for b in arm.data.bones)
    R = lambda rig, M: (rig.matrix_world @ M).to_3x3().normalized()
    fit = BodyFit(base) if BODY == "human" else None
    def span(rest, rr):  # shoulder joints span / hip joints span: a build signature (broad shoulders vs wide hips)
        try: return (rest[rr.b("upperarm", "l")] - rest[rr.b("upperarm", "r")]).length / max(1e-6, (rest[rr.b("thigh", "l")] - rest[rr.b("thigh", "r")]).length)
        except Exception: return None
    if fit and fit.ok:
        pz, h = fit.pel.z, base.height
        sh = fit.width(base.rest[base.b("upperarm", "l")].z - h * 0.12, base.rest[base.b("upperarm", "l")].z - h * 0.05)
        hp = fit.width(pz - h * 0.06, pz + h * 0.02)
        info.append("body build: shoulder-to-hip joint span %.2f" % (span(base.rest, base) or 0))
    base_span = span(base.rest, base) if BODY == "human" else None
    PB = base.b("pelvis") if BODY == "human" else None
    rel0, limb, hinge, neutral, refb, frame = {}, {}, {}, {}, {}, {}
    U = Vector((0, 0, 1))
    for (role, s), names in base.r.items():
        n = names[-1] if role == "spine" else names[0]; b = arm.data.bones[n]; rest = R(arm, b.matrix_local)
        if ANIMAL or role not in SWING or not b.parent: continue
        ref = b.parent
        if role == "head":  # cervical = neck + head together, against the bone below the neck
            nk = base.b("neck"); ref = arm.data.bones[nk].parent if nk and arm.data.bones[nk].parent else b.parent
        if role == "spine":  # thoracolumbar = the whole spine, top bone against the pelvis
            pb = base.b("pelvis"); ref = arm.data.bones[pb] if pb else arm.data.bones[names[0]].parent
            if ref is None: continue
        refb[n] = ref.name
        Rr = R(arm, ref.matrix_local); Ri = Rr.inverted()
        rel0[n] = Ri @ rest
        if role in ("head", "spine"): dw = (base.tail[n] - base.rest[n]).normalized()
        elif role == "clavicle": dw = (base.rest[base.b("upperarm", s)] - base.rest[n]).normalized() if base.b("upperarm", s) else (base.tail[n] - base.rest[n]).normalized()
        else: dw = base.dir(role, s) if s else Vector((0, 0, 1))
        limb[n] = (role, s, rest.inverted() @ dw)
        # JOINT_LIMITS counts swing and twist from the anatomical neutral (upper arm hanging, thigh down), never from
        # the rig's rest: a T-pose rest made every hanging or overhead arm "over the limit" and the bake bent clean
        # clips to pass (Deadstep, 18 Dec, person approved). Bones whose rest is already neutral are unchanged.
        if role in ("upperarm", "thigh"):
            neutral[n] = (Ri @ Vector((0, 0, -1))).normalized(); dn = -U
        else:
            neutral[n] = (Ri @ dw).normalized(); dn = dw
        out = (base.right if s == "r" else -base.right) if s else base.right
        if role in ("upperarm", "thigh"): sag, lat, tref, tsg = base.fwd, out, base.fwd, out          # + twist = external rotation
        elif role in ("lowerarm", "calf"):
            ax, _ = base.flex_axis(role, s); sag = ax.cross(dw).normalized(); lat = dw.cross(sag); tref = tsg = None
        elif role == "hand":
            _, across, palm, _ = base.hand_axes(s); sag, lat, tref, tsg = palm, across, None, None       # + lat = radial (thumb side)
        elif role == "foot": sag, lat, tref, tsg = U, out, U, out                                       # + twist = inversion
        elif role == "clavicle": sag, lat, tref, tsg = U, base.fwd, None, None                          # elevation, protraction
        else: sag, lat, tref, tsg = base.fwd, base.right, None, None                                    # head / spine: flexion = forward
        sign = 1.0
        if tref is not None: sign = 1.0 if dn.cross(tref).dot(tsg) > 0 else -1.0
        frame[n] = (Ri @ sag, Ri @ lat, sign)
        up = {"lowerarm": "upperarm", "calf": "thigh"}.get(role)
        if up and base.b(up, s):
            ub = arm.data.bones[base.b(up, s)]; ax, _ = base.flex_axis(role, s)
            U3 = R(arm, ub.matrix_local).inverted(); hinge[n] = (ub.name, U3 @ ax, U3 @ base.dir(up, s))
    pairs = joint_pairs(base) if not ANIMAL else [(b.parent.name, b.name) for b in arm.data.bones if b.parent and b.parent.parent and not re.search(r"(^|_)ik(_|$)|prop|weapon", b.name, re.I)]; d0 = {p: (base.rest[p[0]] - base.rest[p[1]]).length for p in pairs}
    # shoulder rhythm: an arm raised high must lift the collarbone with it (see girdle_share)
    rhythm = []
    if BODY == "human":
        for sd in "lr":
            cl, ua, lo = base.b("clavicle", sd), base.b("upperarm", sd), base.b("lowerarm", sd)
            if not (cl and ua and lo and arm.data.bones[cl].parent): continue
            ch = arm.data.bones[cl].parent.name; Rc0 = R(arm, arm.data.bones[ch].matrix_local).inverted()
            dn = Rc0 @ Vector((0, 0, -1)); c0 = Rc0 @ (base.rest[ua] - base.rest[cl]).normalized()
            rhythm.append((sd, cl, ua, lo, ch, dn, math.degrees(math.asin(max(-1, min(1, c0.dot(-dn)))))))
    turn_max = json.load(open(os.path.join(ROOT, "_shared", "JointROM", "joint_rom.json"), encoding="utf-8"))["couplings"]["joint_speed"]["params"]["fast_dps"]
    if ANIMAL: info.append("animal or machine: joint distances, bone size and snaps were judged; how far each joint may bend was not")
    seen = 0
    for path in files:
        old = set(bpy.data.actions); objs = load(path); a2, _ = skinned(objs); tag = os.path.basename(path)
        if not a2: fail(tag + ": no armature"); continue
        own = [a for a in bpy.data.actions if a not in old]
        if not own: fail(tag + ": no animation in this file"); continue
        segs = [(bb.name, body_rom.segment_cap(bb.name)[1]) for bb in a2.data.bones if body_rom.segment_cap(bb.name) and bb.parent]
        seg0 = {bb.name: (bb.parent.matrix_local.to_3x3().inverted() @ bb.matrix_local.to_3x3()) for bb in arm.data.bones if bb.parent}  # rig rest, never the clip's posed bind
        spd_bones = [bb.name for bb in a2.data.bones if bb.parent and not any(k in bb.name.lower() for k in ("root", "ik", "twist", "prop", "weapon"))]
        gnd_bones = [bb.name for bb in a2.data.bones if any(k in bb.name.lower() for k in ("foot", "ball", "toe", "calf", "hand")) and "leaf" not in bb.name.lower() and "end" not in bb.name.lower()]
        floor0 = min([(a2.matrix_world @ a2.data.bones[nn].head_local).z for nn in gnd_bones if any(k in nn.lower() for k in ("foot", "ball", "toe"))] or [0.0])
        lost = [n for n in rel0 if n not in a2.pose.bones]
        if lost: fail("%s: its skeleton is not the approved one (no %s)" % (tag, ", ".join(sorted(lost)[:5]))); continue
        if base_span:
            rr = Rig(a2, []); rest2 = {b.name: a2.matrix_world @ b.head_local for b in a2.data.bones}; cs = span(rest2, rr) if all(rr.b(*k) for k in (("upperarm","l"),("upperarm","r"),("thigh","l"),("thigh","r"))) else None
            if cs and abs(cs / base_span - 1) > 0.15:
                fail("%s: its skeleton has other body proportions: shoulder-to-hip span %.2f, this character %.2f (%s). Put the character on the clip set's skeleton, or use clips made for this build"
                     % (tag, cs, base_span, "clip skeleton is narrower at the shoulders or wider at the hips" if cs < base_span else "clip skeleton is broader at the shoulders or narrower at the hips"))
        d_bones = [x.name for x in a2.data.bones if x.parent and x.name in base.rest and not re.search(r"(^|_)ik(_|$)|prop|weapon", x.name, re.I)]
        for act in own:
            # shape-key (KE) or mesh actions in the same file are not skeleton clips: skip them, never crash on them
            if getattr(act, "slots", None) and len(act.slots) and getattr(act.slots[0], "target_id_type", "OBJECT") != "OBJECT": continue
            a2.animation_data_create(); a2.animation_data.action = act
            if hasattr(a2.animation_data, "action_slot") and act.slots and not a2.animation_data.action_slot: a2.animation_data.action_slot = act.slots[0]
            f0, f1 = (int(round(x)) for x in act.frame_range); worst, prev, unit, qprev = {}, {}, None, {}
            # a clip file may store bones with other rest axes (roll) than the approved rig: re-express every pose in
            # the rig's bone axes, or a constant roll offset reads as a huge twist (CombatMegaPack, 19 Dec: hand 74 deg)
            # clip files from Blender/UE store a posed bind ("rebind using time zero pose"): a clip's own rest is
            # NOT the skeleton rest, so poses are judged absolutely against the approved rig (same bone axes).
            # 19 Dec: a per-clip rest correction here made faults vanish or appear falsely; never re-add it.
            CC = {}
            Rc = lambda n: R(a2, P[n].matrix) @ CC[n] if n in CC else R(a2, P[n].matrix)
            def note(key, val, f, text):
                if ALLV is not None: ALLV.append([tag, act.name, f, list(map(str, key)), text])
                if key not in worst or val > worst[key][0]: worst[key] = (val, f, text)
            for f in range(f0, f1 + 1):
                bpy.context.scene.frame_set(f); P = a2.pose.bones; seen += 1
                H = {n: a2.matrix_world @ P[n].head for p in pairs for n in p if n in P}
                d = {p: (H[p[0]] - H[p[1]]).length for p in pairs if p[0] in H and p[1] in H}
                big = sorted(d[p] / d0[p] for p in d if d0[p] > base.size * 0.08); unit = unit or (big[len(big) // 2] if big else 1.0)
                for p in d:  # unit: the clip file may be in other units than the rig
                    off = abs(d[p] / unit - d0[p]); mm = base.height / 1700.0 if BODY == "human" else base.size / 700.0
                    if off > max(DIST["joint_drift_mm"] * mm, d0[p] * 0.03): note(("gap",) + p, off / d0[p], f, "%s and %s are %.0f%% off their distance (dislocated)" % (p[0], p[1], 100 * off / d0[p]))
                if ANIMAL:
                    fps = bpy.context.scene.render.fps / max(1e-6, bpy.context.scene.render.fps_base)
                    for n in d_bones:
                        q = P[n]; sc, ps = q.matrix.to_scale(), q.parent.matrix.to_scale()
                        if max(abs(sc[i] / max(1e-6, ps[i]) - 1) for i in range(3)) > DIST["bone_scale_tol"] + 0.01: note(("scale", n), 1, f, "%s changes size" % n)
                        ql = (q.parent.matrix.to_3x3().normalized().inverted() @ q.matrix.to_3x3().normalized()).to_quaternion()
                        if n in prev:
                            t = math.degrees(prev[n].rotation_difference(ql).angle); t = min(t, 360 - t) * fps
                            if t > turn_max: note(("jump", n), t, f, "%s snaps round: %.0f degrees a second, limit %d" % (n, t, turn_max))
                        prev[n] = ql
                st, pend = {}, []
                for n, (role, s, ld) in limb.items():
                    q = P[n]; sc = q.matrix.to_scale(); ps = q.parent.matrix.to_scale() if q.parent else sc
                    if max(abs(sc[i] / max(1e-6, ps[i]) - 1) for i in range(3)) > DIST["bone_scale_tol"] + 0.01: note(("scale", n), 1, f, "%s changes size" % n)
                    if n not in refb or refb[n] not in P: continue
                    D = rel0[n].inverted() @ (Rc(refb[n]).inverted() @ Rc(n))
                    cur = rel0[n] @ D @ ld
                    swing = math.degrees(neutral[n].angle(cur))
                    Nq = (rel0[n] @ ld).rotation_difference(neutral[n]).to_matrix()
                    qd = ((Nq @ rel0[n]).inverted() @ rel0[n] @ D).to_quaternion()
                    t = math.degrees(2 * math.atan2(Vector((qd.x, qd.y, qd.z)).dot(ld), qd.w)); t = (t + 180) % 360 - 180
                    jn = JOINT_OF[role]; fs, fl, sg = frame[n]
                    sa, la, _ = body_rom.split_swing(neutral[n], cur, fs, fl)
                    tl = None if swing >= 150 or role in ("lowerarm", "hand") else t * sg
                    st.setdefault(s, {})[jn] = (swing if jn == "knee" else sa, la, tl) if jn != "knee" else (swing, tl)
                    for axn, val, lv, e in body_rom.excess(jn, sa, la, tl):
                        if val > lv + 1: pend.append((s, jn, axn, ("rom", n, axn), e, "%s %s %.0f degrees, limit %d (%s)" % (n, axn, val, lv, jn)))
                    if role in ("lowerarm", "hand"):  # rig skin caps (twist bones carry more roll)
                        L = body_rom.lim(jn); lim = (L["twist_with_twist_bones"] if role == "lowerarm" else L["roll_with_twist_bones"]) if tw else (L["twist"] if role == "lowerarm" else L["roll"])
                        if abs(t) > lim + 1 and swing < 150: note(("twist", n), abs(t), f, "%s is twisted %.0f degrees, limit %d" % (n, abs(t), lim))
                    if n in prev and swing < 150 and abs((t - prev[n] + 180) % 360 - 180) > 45: note(("jump", n), 999, f, "%s snaps round in one frame" % n)
                    prev[n] = t
                for sd, ss in st.items():  # ROM v2 couplings (joint_rom.json couplings, gate:true)
                    cf, exc = body_rom.coupled(ss)
                    for (s2, jn, axn, key, e, text) in pend:
                        if s2 == sd and (jn, axn) not in exc: note(key, e, f, text)
                    for rule, text, ra in cf: note(("coup", rule, sd), ra, f, "%s side: %s" % ({"l": "left", "r": "right"}.get(sd, "centre"), text))
                for (s2, jn, axn, key, e, text) in pend:
                    if s2 not in st: note(key, e, f, text)
                for n, cap in () if ANIMAL else segs:  # one bone may not take a whole chain's bend
                    if n in P and P[n].parent:
                        ang = math.degrees((seg0[n].inverted() @ (P[n].parent.matrix.to_3x3().inverted() @ P[n].matrix.to_3x3())).to_quaternion().angle)
                        ang = min(ang, 360 - ang)
                        if ang > cap + 1: note(("seg", n), ang / cap, f, "%s alone bends %.0f degrees, limit %d: spread the bend over the chain" % (n, ang, cap))
                fps = bpy.context.scene.render.fps / max(1e-6, bpy.context.scene.render.fps_base)
                vmax = SPD["fast_dps"] if any(w in act.name.lower() or w in tag.lower() for w in SPD["fast_words"]) else SPD["max_dps"]
                for n in () if ANIMAL else spd_bones:
                    if n not in P or not P[n].parent: continue
                    Ql = (P[n].parent.matrix.to_3x3().inverted() @ P[n].matrix.to_3x3()).to_quaternion()
                    if n in qprev:
                        dps = math.degrees(qprev[n].rotation_difference(Ql).angle); dps = min(dps, 360 - dps) * fps
                        if dps > vmax: note(("speed", n), dps / vmax, f, "%s turns %.0f degrees/s, limit %d (a pop or a too-fast key)" % (n, dps, vmax))
                    qprev[n] = Ql
                if unit and not ANIMAL:
                    # floor = world z 0; each joint compared with its own rest height on the approved rig (a clip's
                    # bind is posed, so its rest feet are not the floor). Feet above the floor in a grounded clip = floating.
                    g_ = GND * base.height / 1.75; low = None
                    for n in gnd_bones:
                        if n in P and n in arm.data.bones:
                            ft = any(k in n.lower() for k in ("foot", "ball"))
                            z = (a2.matrix_world @ P[n].head).z / unit - ((base.W @ arm.data.bones[n].head_local).z if ft else floor0 / unit)
                            if z < -g_: note(("ground", n.rsplit("_", 1)[-1]), -z / g_, f, "%s is %.0f cm below the floor" % (n, -100 * z * 1.75 / base.height))
                            if any(k in n.lower() for k in ("foot", "ball")): low = z if low is None else min(low, z)
                    airborne = any(w in (act.name + tag).lower() for w in ("jump", "fall", "dodge", "roll", "leap", "land"))
                    if low is not None and not airborne and low > FLT * base.height / 1.75:
                        note(("float",), low / (FLT * base.height / 1.75), f, "both feet float %.0f cm above the floor" % (100 * low * 1.75 / base.height))
                    hd = base.b("head")
                    if hd and hd in P:
                        hc = a2.matrix_world @ P[hd].head; hr = base.height * 0.065 * unit
                        hc = hc + (a2.matrix_world @ P[hd].tail - hc) * 0.5
                        for sd in "lr":
                            hn = base.b("hand", sd)
                            if hn and hn in P and (a2.matrix_world @ P[hn].head - hc).length < hr * SC["head_frac"]: note(("inhead", sd), 1, f, "the %s wrist is inside the head" % ("left" if sd == "l" else "right"))
                    for sd, od in (("l", "r"), ("r", "l")):
                        fo, ca, fo2 = base.b("foot", sd), base.b("calf", od), base.b("foot", od)
                        if all(x and x in P for x in (fo, ca, fo2)):
                            A_, B_ = a2.matrix_world @ P[ca].head, a2.matrix_world @ P[fo2].head; X_ = a2.matrix_world @ P[fo].head
                            t_ = max(0.0, min(1.0, (X_ - A_).dot(B_ - A_) / max(1e-9, (B_ - A_).length_squared)))
                            dd = (X_ - (A_ + (B_ - A_) * t_)).length / unit * 1.75 / base.height
                            if t_ < 0.85 and dd < SC["ankle_shin_cm"] / 100: note(("shin", sd), 1, f, "the %s ankle passes through the other shin (%.0f cm)" % ("left" if sd == "l" else "right", dd * 100))
                if fit and fit.ok and PB in P:
                    Mp = a2.matrix_world @ P[PB].matrix; Mb = base.W @ arm.data.bones[PB].matrix_local
                    T = Mb @ Matrix.Diagonal((1 / unit, 1 / unit, 1 / unit, 1)) @ Mp.inverted() if unit else None
                    if T is not None:
                        to = lambda w: (lambda v: ((v - fit.pel).dot(fit.R), (v - fit.pel).dot(fit.F), v.z))(T @ w)
                        for sd in "lr":
                            ch = [base.b(x, sd) for x in ("upperarm", "lowerarm", "hand")]
                            if not all(c in P for c in ch): continue
                            J = [a2.matrix_world @ P[c].head for c in ch]
                            # any part of the arm through the body counts (behind the back, through the hips), not only
                            # deep elbows: sample the whole upper arm, forearm and hand (person's rule, 19 Dec)
                            PTS = [J[0] + (J[1] - J[0]) * 0.55, J[0] + (J[1] - J[0]) * 0.8, J[1], (J[1] + J[2]) / 2, J[2], J[2] + (J[2] - J[1]) * 0.25]
                            KN = (0, 0, 0, 1, 2, 3)
                            for k_, w in enumerate(PTS):
                                k = KN[k_]; dep = fit.depth_inside(to(w))
                                if k_ < 2: k = 0
                                if dep > SC.get("inbody_frac", 0.30): note(("inbody", sd, k > 1), dep, f, "the %s %s goes %.0f%% deep into the %s (clip made for a narrower body, often a female clip on a male body)"
                                                   % ("left" if sd == "l" else "right", ("upper arm" if k_ < 2 else "elbow", "forearm", "hand", "hand")[k], 100 * dep, "hips/legs" if to(w)[2] < fit.pel.z + base.height * 0.05 else "torso"))
                        kn = [base.b("calf", x) for x in "lr"]
                        if all(k in P for k in kn):
                            kl, kr = (to(a2.matrix_world @ P[k].head) for k in kn)
                            gap = kr[0] - kl[0]; need_gap = fit.width(kl[2] - base.height * 0.02, kl[2] + base.height * 0.02) * 0.30
                            if gap < need_gap: note(("knees",), need_gap - gap, f, "the knees cross or pass through each other (%.0f cm apart, needs %.0f): a narrow, crossing walk, often a female clip on a broader body"
                                                   % (100 * gap / (base.height / 1.75), 100 * need_gap / (base.height / 1.75)))
                for sd, cl, ua, lo, ch, dn, lift0 in rhythm:
                    if not all(x in P for x in (cl, ua, lo, ch)): continue
                    Rc_ = Rc(ch).inverted(); hw = lambda n: a2.matrix_world @ P[n].head
                    elev = math.degrees(dn.angle(Rc_ @ (hw(lo) - hw(ua)).normalized()))
                    lift = math.degrees(math.asin(max(-1, min(1, (Rc_ @ (hw(ua) - hw(cl)).normalized()).dot(-dn))))) - lift0
                    need = girdle_share(elev) * 0.35
                    if elev > 110 and lift < need: note(("rhythm", sd), need - lift, f, "the %s arm is raised %.0f degrees but the collarbone lifts only %.0f (needs %.0f+): "
                        "the shoulder looks dislocated. Key the clavicle up with the arm (about 1 degree per 3 above 30)" % ("left" if sd == "l" else "right", elev, lift, need))
                for n, (u, ax, ud) in hinge.items():
                    ld = Rc(u).inverted() @ (Rc(n) @ limb[n][2])
                    side = math.degrees(math.atan2(ud.cross(ld).dot(ax), ud.dot(ld)))
                    if side < -10: note(("back", n), -side, f, "%s bends backwards by %.0f degrees" % (n, -side))
            for v, f, text in worst.values(): fail("%s / %s frame %d: %s" % (tag, act.name, f, text))
            info.append("%s / %s: %d frames" % (tag, act.name, f1 - f0 + 1))
        for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    if not seen: fail("no frames were checked")

try:
    check_model() if MODE == "model" else check_clips(A[3:])
except SystemExit as e: fail(str(e))
except Exception as e:
    import traceback; traceback.print_exc(); fail("the check crashed, so nothing is proven: %r" % e)
if ALLV is not None: json.dump(ALLV, open(os.path.join(OUT, "violations.json"), "w", encoding="utf-8"))
json.dump({"ok": not fails, "fails": fails, "info": info, "sheets": sheets}, open(os.path.join(OUT, "result.json"), "w", encoding="utf-8"), indent=1)
print("JOINT-OK" if not fails else "JOINT-FAIL total %d" % len(fails))
