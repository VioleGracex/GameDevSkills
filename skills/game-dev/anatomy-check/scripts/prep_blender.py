"""Runs inside Blender (started by anatomy_check.py). Turns any input into one clean model.blend that every check can read:
the character, its armature, the held items, every clip as an action. Never saves the file it opened.

The character is the armature that moves the most skin. A pose that is not the rest pose and not a clip is kept as the action "current pose"."""
import math, bpy, json, os, re, sys
from mathutils import Matrix
J = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); OUT = J["out"]
def die(m): print("PREP-ERROR: " + m, flush=True); sys.exit(2)
def imp(path):
    had = set(bpy.data.objects); acts = set(bpy.data.actions); ext = os.path.splitext(path)[1].lower()
    if ext == ".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".blend":
        with bpy.data.libraries.load(path) as (a, b): b.objects, b.actions = list(a.objects), list(a.actions)
        for o in b.objects:
            if o: bpy.context.scene.collection.objects.link(o)
    else: die("cannot read " + ext + " files; use .blend, .fbx, .glb or .gltf")
    return [o for o in bpy.data.objects if o not in had], [a for a in bpy.data.actions if a not in acts]
def skins(a):
    return [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == a for m in o.modifiers)]
if J["model"].lower().endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=J["model"], use_scripts=False)
else: bpy.ops.wm.read_factory_settings(use_empty=True); imp(J["model"])
if bpy.context.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
sc = bpy.context.scene; notes = []
arms = [o for o in sc.objects if o.type == "ARMATURE"]
if J.get("armature"): arms = [a for a in arms if a.name == J["armature"]]
if not arms: die("no armature" + (" named " + J["armature"] if J.get("armature") else " in this file"))
arm = max(arms, key=lambda a: sum(len(o.data.vertices) for o in skins(a))); body = skins(arm)
if not body: die("nothing is skinned to the armature " + arm.name)
if any(re.search(r"_LOD[1-9]$", o.name, re.I) for o in body):
    drop = [o for o in body if re.search(r"_LOD[1-9]$", o.name, re.I)]; notes.append("left out lower detail copies: " + ", ".join(o.name for o in drop)); body = [o for o in body if o not in drop]
hidden = [o.name for o in body if o.hide_render or o.hide_get()]
if hidden: notes.append("hidden meshes are not checked: " + ", ".join(hidden)); body = [o for o in body if o.name not in hidden]
if not body: die("every mesh on " + arm.name + " is hidden")

# ---- held items: named by the person, or a separate mesh that hangs on a hand
bone = lambda n: re.sub(r"^(mixamorig\d*:|def[-_])", "", n.lower())
def hand_side(n):
    n = bone(n)
    if not re.search(r"hand|wrist|palm|weapon|gun|rifle|sword|blade|spear|shield|tool|held|prop|grip|item|thumb|index|middle|ring|pinky", n): return None
    m = re.search(r"(?:^|[._\- ])(l|r|left|right)(?:$|[._\- ])|(left|right)", n); return (m.group(1) or m.group(2))[0] if m else "?"
props = {}
for n in J.get("props", []):
    o = bpy.data.objects.get(n)
    if not o or o.type != "MESH": die("no mesh called '%s' in this file. Meshes: %s" % (n, ", ".join(x.name for x in bpy.data.objects if x.type == "MESH")[:900]))
    props[n] = "?"
def holder(o):
    if o.parent == arm and o.parent_type == "BONE": return o.parent_bone
    for c in o.constraints:
        if c.type in ("CHILD_OF", "COPY_TRANSFORMS", "COPY_LOCATION") and getattr(c, "target", None) == arm: return c.subtarget
        if c.type == "ARMATURE":
            for t in c.targets:
                if t.target == arm: return t.subtarget
    return holder(o.parent) if o.parent and o.parent != arm else None
for o in sc.objects:
    if o.type != "MESH" or o.hide_render: continue
    if o in body:
        used = set()
        for v in o.data.vertices:
            used.update(o.vertex_groups[g.group].name for g in v.groups if g.weight > .01 and g.group < len(o.vertex_groups))
            if len(used) > 1: break
        h = next(iter(used)) if len(used) == 1 else None      # a rigid piece on one bone
        if h and re.search(r"glove|gaunt|nail|finger|cuff|ring|watch", o.name, re.I): h = None
    else: h = holder(o)
    s = hand_side(h) if h else None
    if s and (o.name not in props or props[o.name] == "?"): props[o.name] = s
body = [o for o in body if o.name not in props]
if not body: die("only held items are skinned to " + arm.name)
if J.get("side"): props = {k: J["side"] for k in props}

# ---- clips
def skeletal(a):
    s = getattr(a, "slots", None)
    if s is not None and len(s) and all(x.target_id_type not in ("OBJECT", "UNSPECIFIED") for x in s): return False
    curves = list(getattr(a, "fcurves", []) or [])
    if not curves:
        for l in getattr(a, "layers", []):
            for st in l.strips:
                for b in getattr(st, "channelbags", []): curves += list(b.fcurves)
    names = {m.group(1) for m in (re.match(r'pose\.bones\["(.+?)"\]', c.data_path) for c in curves) if m}
    return bool(names) and len(names & set(arm.data.bones.keys())) >= .5 * len(names)
ad = arm.animation_data_create(); shown, frame = ad.action, sc.frame_current
live = {p.name: p.matrix.copy() for p in arm.pose.bones} if (arm.data.pose_position == "POSE") else {}
moved = [n for n, m in live.items() if max(abs((m - arm.data.bones[n].matrix_local)[i][j]) for i in range(3) for j in range(3)) > .01]
own = [a for a in bpy.data.actions if skeletal(a)]
clips = {}
for a in own: clips[a.name] = (a, J["model"])
lost, posed = [], []
# a clip file without a body has a posed frame as its rest pose: its keys are only right on its own skeleton, so its real pose is copied over
def rel(bones, b): return bones[b].matrix_local if not bones[b].parent else bones[b].parent.matrix_local.inverted() @ bones[b].matrix_local
def other_rest(ca):
    A, B = arm.data.bones, ca.data.bones; w = arm.matrix_world.to_quaternion().inverted() @ ca.matrix_world.to_quaternion(); worst = 0
    for n in set(A.keys()) & set(B.keys()):
        q = rel(A, n).to_quaternion(); k = rel(B, n).to_quaternion(); k = k if B[n].parent else w @ k
        if bool(A[n].parent) == bool(B[n].parent): t = math.degrees(q.rotation_difference(k).angle); worst = max(worst, min(t, 360 - t))
    return worst
def sample(ca, a):
    cd = ca.animation_data_create(); cd.action = a; ss = [x for x in getattr(a, "slots", []) if x.target_id_type in ("OBJECT", "UNSPECIFIED")]
    if ss and not cd.action_slot: cd.action_slot = ss[0]
    order = sorted(arm.pose.bones, key=lambda p: len(p.parent_recursive)); M = {}
    for f in range(int(a.frame_range[0]), int(round(a.frame_range[1])) + 1):
        sc.frame_set(f); C = arm.matrix_world.inverted() @ ca.matrix_world; M[f] = m = {}
        for p in order:
            c = ca.pose.bones.get(p.name)
            if c: l, r, _ = (C @ c.matrix).decompose(); m[p.name] = Matrix.LocRotScale(l, r, c.matrix.to_scale())
            else: m[p.name] = m[p.parent.name] @ rel(arm.data.bones, p.name) if p.parent else p.bone.matrix_local.copy()
    return a.name, order, M
for path in J.get("clips", []):
    objs, acts = imp(path); acts = [a for a in acts if skeletal(a)]; stem = os.path.splitext(os.path.basename(path))[0]
    if not acts: lost.append(os.path.basename(path) + ": no clip in it for this skeleton")
    ca = max((o for o in objs if o.type == "ARMATURE"), key=lambda o: len(set(o.data.bones.keys()) & set(arm.data.bones.keys())), default=None); turn = other_rest(ca) if ca and acts else 0
    for a in acts:
        a.name = stem if len(acts) == 1 else stem + " " + a.name
        if turn > .5: posed.append((sample(ca, a), path)); a.name += " (file)"
        else: clips[a.name] = (a, path)
        print("PREP-REST %s: rest pose differs by %.1f degrees%s" % (stem, turn, ", its real pose is copied" if turn > .5 else ""), flush=True)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
want = [w.lower() for w in J.get("actions", [])]
if want:
    clips = {n: v for n, v in clips.items() if n.lower() in want}
    posed = [x for x in posed if x[0][0].lower() in want]
    if not clips and not posed: die("none of these clips is in the file: " + ", ".join(J["actions"]))
# constraints, control rigs and unkeyed poses live only in this file: bake what is on screen into an action
driven = any(p.constraints for p in arm.pose.bones)
def clear():
    for p in arm.pose.bones: p.matrix_basis = Matrix.Identity(4)
def slot(a):
    ad.action = a
    ss = [s for s in getattr(a, "slots", []) if s.target_id_type in ("OBJECT", "UNSPECIFIED")]
    if ss:
        if not ad.action_slot: ad.action_slot = ss[0]
def bake(name, f0, f1):
    order = sorted(arm.pose.bones, key=lambda p: len(p.parent_recursive)); M = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); M[f] = {p.name: p.matrix.copy() for p in order}
    return name, order, M
def write(b):
    name, order, M = b; a = bpy.data.actions.new(name); ad.action = a; old = {}
    for f, mm in M.items():
        for p in order:
            rest = p.bone.matrix_local; q = (rest.inverted() @ mm[p.name]) if not p.parent else ((p.parent.bone.matrix_local.inverted() @ rest).inverted() @ mm[p.parent.name].inverted() @ mm[p.name])
            p.rotation_mode = "QUATERNION"; l, r, s = q.decompose()
            if p.name in old and old[p.name].dot(r) < 0: r.negate()
            old[p.name] = r.copy(); p.location, p.rotation_quaternion, p.scale = l, r, s
            for k in ("location", "rotation_quaternion", "scale"): p.keyframe_insert(k, frame=f)
    return a
baked = []
if driven and clips:
    for n, (a, p) in list(clips.items()):
        slot(a); baked.append((bake(n, int(a.frame_range[0]), int(round(a.frame_range[1]))), p)); a.name = n + " (rig)"
    notes.append("this rig has constraints: every clip was baked to plain bone keys for the check")
elif not shown and moved and not want and not posed: baked.append((bake("current pose", frame, frame), J["model"])); notes.append("the pose on screen is checked as 'current pose'")
if posed: baked += posed; notes.append("%d clip files have another rest pose than the model (no body in the file): their real poses were copied onto it" % len(posed))
if baked:
    for p in arm.pose.bones:
        for c in list(p.constraints): p.constraints.remove(c)
        p.bone.use_inherit_rotation = True; p.bone.use_local_location = True; p.bone.inherit_scale = "FULL"      # the keys below hold the whole turn from parent to child
    if driven: clips = {}
    for b, p in baked:
        a = write(b); clips[b[0]] = (a, p); ad.action = None; slot(a); M = b[2]; off = (0, "", 0)                   # the copy must stand exactly like the original
        for f in sorted({min(M), (min(M) + max(M)) // 2, max(M)}):
            sc.frame_set(f); bpy.context.view_layer.update()
            for q in arm.pose.bones:
                m = M[f][q.name]; d = (q.matrix.translation - m.translation).length * arm.matrix_world.median_scale; t = math.degrees(q.matrix.to_quaternion().rotation_difference(m.to_quaternion()).angle); t = min(t, 360 - t)
                off = max(off, (d * 100 + t, q.name, f))
        print("PREP-COPY %s: worst bone %s off by %.2f (cm + degrees) at frame %d" % (b[0], off[1], off[0], off[2]), flush=True)
        if off[0] > 1: die("the control rig could not be copied exactly (%s is off in frame %d). Bake the clip to plain bone keys in Blender first" % (off[1], off[2]))
ad.action = None
for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
clear()
for a in list(bpy.data.actions):
    if a not in [x for x, _ in clips.values()]: bpy.data.actions.remove(a)
for a, _ in clips.values(): a.use_fake_user = True
keep = {arm, *body, *[bpy.data.objects[n] for n in props]}
for o in list(bpy.data.objects):
    if o not in keep:
        if any(k.parent == o for k in keep):
            for k in [k for k in keep if k.parent == o]: w = k.matrix_world.copy(); k.parent = None; k.matrix_world = w
        bpy.data.objects.remove(o, do_unlink=True)
for o in keep:
    if o.name not in sc.collection.all_objects: sc.collection.objects.link(o)
    o.hide_set(False); o.hide_viewport = o.hide_render = False
arm.data.pose_position = "POSE"; bpy.context.view_layer.update()
zs = [(o.matrix_world @ v.co).z for o in body for v in o.data.vertices]
have = {hand_side(b.name) for b in arm.data.bones if re.search("index|thumb", bone(b.name))}
R = {n: [int(a.frame_range[0]), int(round(a.frame_range[1]))] for n, (a, _) in clips.items()}
info = dict(model=J["model"], armature=arm.name, bones=len(arm.data.bones), meshes=[o.name for o in body], vertices=sum(len(o.data.vertices) for o in body), props=props, clips=R,
            source={n: p for n, (_, p) in clips.items()}, height=max(zs) - min(zs), fingers=bool(have), fps=sc.render.fps, notes=notes, lost=lost, blender=bpy.app.version_string)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "model.blend"), compress=False, copy=False)
# one posed file per held clip and moment: the hand check reads the open pose
hold = []
if props:
    for n in sorted(clips) if clips else [None]:
        g = J.get("grips", 3) - 1; fs = sorted({R[n][0] + round((R[n][1] - R[n][0]) * i / g) for i in range(g + 1)}) if n else [sc.frame_current]
        if n: slot(clips[n][0])
        sc.frame_set(fs[0]); f = os.path.join(OUT, "hold_%02d.blend" % len(hold)); bpy.ops.wm.save_as_mainfile(filepath=f, copy=True); hold.append(dict(clip=n or "rest", file=f, frames=fs))
# which hand holds it, when the file does not say: the nearest one in the middle of the first clip
hands = [(p, hand_side(p.name)) for p in arm.pose.bones if re.match(r"^((left|right)[ _.]?)?(hand|wrist)([._\- ](l|r|left|right))?$", bone(p.name))]
for n, s in props.items():
    if s == "?" and hands:
        o = bpy.data.objects[n];
        c = sum((o.matrix_world @ v.co for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices), Matrix().to_translation()) / max(1, len(o.data.vertices))
        props[n] = min(hands, key=lambda h: ((arm.matrix_world @ h[0].head) - c).length)[1] or "?"
info["hold"] = hold
json.dump(info, open(os.path.join(OUT, "info.json"), "w", encoding="utf-8"), indent=1); print("PREP-DONE", len(clips), "clips", len(props), "items", flush=True)
