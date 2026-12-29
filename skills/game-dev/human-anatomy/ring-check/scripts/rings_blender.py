"""Runs inside Blender (started by ring_check.py). Reads one JSON job, never saves the opened file.
Cuts the skin into rings across each limb, posed and at rest, picks the worst frame, writes data.npz + rings.json."""
import bpy, json, math, os, re, sys
import numpy as np
from mathutils import Vector

J = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); OUT = J["out"]
def die(m): print("ERROR: " + m, flush=True); sys.exit(2)

def imp(path):
    before = set(bpy.data.objects); ext = os.path.splitext(path)[1].lower()
    if ext == ".fbx": bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    elif ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    else: die("unsupported file " + path)
    return [o for o in bpy.data.objects if o not in before]

if J["model"].lower().endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=J["model"], use_scripts=False)
else: bpy.ops.wm.read_factory_settings(use_empty=True); imp(J["model"])
sc = bpy.context.scene

# ---- the character: the armature that moves the most visible skin
def skin(arm):
    return [o for o in sc.objects if o.type == "MESH" and not o.hide_render and o.visible_get() and o.vertex_groups and
            (o.parent == arm or any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers))]
arms = [o for o in sc.objects if o.type == "ARMATURE" and (not J["armature"] or o.name == J["armature"])]
if not arms: die("no armature" + (" named " + J["armature"] if J["armature"] else ""))
arm = max(arms, key=lambda a: sum(len(o.data.vertices) for o in skin(a))); body = skin(arm)
if not body: die("no visible skinned mesh on armature " + arm.name)

# ---- bone names -> limb parts (UE, Mixamo-style, Rigify, Mesh2Motion, Quaternius)
PARTS = [("lowerarm", r"^(lower_?arm|fore_?arm|low_?arm)$"), ("upperarm", r"^(upper_?arm|up_?arm|arm)$"),
         ("clavicle", r"^(clavicle|shoulder|collar)$"), ("hand", r"^(hand|wrist)$"),
         ("thigh", r"^(thigh|up_?leg|upper_?leg)$"), ("calf", r"^(calf|shin|lower_?leg|low_?leg|leg)$"), ("foot", r"^(foot|ankle)$")]
def side_part(name):
    n = re.sub(r"^(mixamorig\d*:|def[-_])", "", name.lower()); s = ""
    for rx, k in ((r"left|(^|[._\- ])l($|[._\- ])", "l"), (r"right|(^|[._\- ])r($|[._\- ])", "r")):
        if re.search(rx, n): s, n = k, re.sub(rx, "", n, count=1); break
    n = n.strip("._- ")
    return next((p + "_" + s for p, rx in PARTS if s and re.match(rx, n)), None)
BONE = {}
for b in arm.data.bones:
    k = side_part(b.name)
    if k and k not in BONE: BONE[k] = b.name
for kv in filter(None, J["map"].split(",")):
    k, b = kv.split("=", 1)
    if b not in arm.data.bones: die("--map: no bone " + b)
    BONE[k] = b
NEXT = {"upperarm": "lowerarm", "lowerarm": "hand", "thigh": "calf", "calf": "foot"}
STATIONS = {"arms": {"upperarm": (.12, .25, .4, .55, .7, .85), "lowerarm": (.35, .65)},
            "legs": {"thigh": (.3, .45, .6, .75, .88), "calf": (.12, .3, .5, .7)}}[J["limbs"]]
JOINT = {("upperarm", .12), ("upperarm", .85), ("thigh", .88), ("calf", .12)}   # next to a joint: oval by nature, judge by eye
ROOT = {("upperarm", .12), ("upperarm", .25), ("thigh", .3)}                    # may run into the body even at rest
LIMBS = [(p + "_" + s, NEXT[p] + "_" + s, t) for s in "lr" for p, ts in STATIONS.items() for t in ts]
miss = sorted({k for a, b, _ in LIMBS for k in (a, b) if k not in BONE})
if miss: die("bones not recognised: %s. Name them with --map \"%s=<bone>\". Bones: %s" % (", ".join(miss), miss[0], ", ".join(b.name for b in arm.data.bones)[:1500]))
print("BONES", {k: BONE[k] for k in sorted(BONE)})

# each vertex belongs to the limb part that moves it most (twist and helper bones count as their limb)
main = {v: k for k, v in BONE.items()}
def owner(b):
    while b and b.name not in main: b = b.parent
    return main[b.name] if b else ""
OWN = {b.name: owner(b) for b in arm.data.bones}
SKIP = [x.strip().lower() for x in J.get("skip", "").split(",") if x.strip()]
SKIN, IDX = [], {}                              # IDX: limb part -> number (text compares are slow on dense bodies)
for o in body:
    for m in o.modifiers:                      # skinning only: other modifiers change the vertex count
        if m.type != "ARMATURE": m.show_viewport = False
        else: m.show_viewport = True
    gn = {g.index: OWN.get(g.name) for g in o.vertex_groups}; own = []
    for v in o.data.vertices:
        w = {}
        for g in v.groups:
            k = gn.get(g.group)
            if k is not None and g.weight > 0: w[k] = w.get(k, 0) + g.weight
        own.append(max(w, key=w.get) if w else "")
    if any(x in o.name.lower() for x in SKIP): own = [""] * len(own)      # drawn, never measured
    else:
        off_m = {i for i, m in enumerate(o.data.materials) if m and any(x in m.name.lower() for x in SKIP)}
        for p in o.data.polygons if off_m else ():
            if p.material_index in off_m:
                for v in p.vertices: own[v] = ""
    e = np.empty(len(o.data.edges) * 2, np.int64); o.data.edges.foreach_get("vertices", e)
    le = np.empty(len(o.data.loops), np.int64); o.data.loops.foreach_get("edge_index", le)
    ls = np.empty(len(o.data.polygons), np.int64); o.data.polygons.foreach_get("loop_start", ls)
    SKIN.append((o, np.array([IDX.setdefault(k, len(IDX)) for k in own], np.int16), e.reshape(-1, 2), le, ls))

import time; T0 = time.time()
def mesh_now():
    dg = bpy.context.evaluated_depsgraph_get(); r = []
    for o, *_ in SKIN:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); ev.to_mesh_clear()
        M = np.array(o.matrix_world); r.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    return r
def head(k): return np.array(arm.matrix_world @ arm.pose.bones[BONE[k]].head)

def hull(P):
    P = sorted(set(map(tuple, P)))
    def half(s):
        h = []
        for p in s:
            while len(h) >= 2 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    return np.array(half(P)[:-1] + half(P[::-1])[:-1])

def ring(V, a, b, t):
    A, B = head(a), head(b); L = np.linalg.norm(B - A)
    if L < 1e-9: return None
    n = (B - A) / L; P = A + (B - A) * t; pts = []; cutopen = False
    own = {a} | ({"clavicle" + a[-2:]} if a.startswith("upperarm") and t < .3 else set())
    for (o, ow, e, le, ls), c in zip(SKIN, V):
        d = (c - P) @ n; i, j = e[:, 0], e[:, 1]
        mine = np.isin(ow, [IDX[x] for x in own if x in IDX]); cr = d[i] * d[j] < 0; k = cr & (mine[i] | mine[j])
        if len(ls) and k.any():                # a face cut by the plane with one edge ours and one the chest's: the loop runs on into the body
            cutopen |= bool((np.logical_or.reduceat(k[le], ls) & np.logical_or.reduceat((cr & ~k)[le], ls)).any())
        i, j = i[k], j[k]
        x = c[i] + (c[j] - c[i]) * (d[i] / (d[i] - d[j]))[:, None]
        pts.append(x[np.linalg.norm(x - P, axis=1) < .75 * L])
    pts = np.concatenate(pts)
    if len(pts) < 6: return None
    lab = -np.ones(len(pts), int); k = 0       # a folded limb lies beside this one: keep the loop round this bone
    for s in range(len(pts)):
        if lab[s] >= 0: continue
        st = [s]; lab[s] = k
        while st:
            q = st.pop(); nb = np.where((lab < 0) & (np.linalg.norm(pts - pts[q], axis=1) < .25 * L))[0]; lab[nb] = k; st.extend(nb)
        k += 1
    good = [c for c in range(k) if (lab == c).sum() >= 6]
    if not good: return None
    pts = pts[lab == min(good, key=lambda c: np.linalg.norm(pts[lab == c].mean(0) - P))]
    u = np.array(Vector(n).orthogonal().normalized()); v = np.cross(n, u)
    H = hull(np.stack([(pts - P) @ u, (pts - P) @ v], 1) / L)
    if len(H) < 3: return None
    N = np.roll(H, -1, 0); sides = np.linalg.norm(N - H, axis=1); area = .5 * abs((H[:, 0] * N[:, 1] - N[:, 0] * H[:, 1]).sum())
    w = [np.ptp(H @ np.array([math.cos(r), math.sin(r)])) for r in np.radians(np.arange(0, 180, 5))]
    return dict(open=bool(cutopen and sides.max() > .25 * sides.sum()), area=float(area), flat=float(min(w) / max(w)), pts=P + (H[:, :1] * u + H[:, 1:] * v) * L)
def rings():
    bpy.context.view_layer.update(); V = mesh_now()
    return V, {(a, t): ring(V, a, b, t) for a, b, t in LIMBS}

# ---- clip
ad = arm.animation_data_create()
def use(a):
    ad.action = a
    if getattr(a, "slots", None) and not ad.action_slot:
        s = [x for x in a.slots if x.target_id_type in ("OBJECT", "UNSPECIFIED")]
        if s: ad.action_slot = s[0]
rest_len = {k: arm.data.bones[b].length for k, b in BONE.items()}
if J["clip"]:
    old = set(bpy.data.actions); new = imp(J["clip"]); acts = [a for a in bpy.data.actions if a not in old]
    if J["action"]: acts = [a for a in acts if J["action"].lower() in a.name.lower()]
    src = next((o for o in new if o.type == "ARMATURE"), None)
    if not acts or not src: die("no matching animation in " + J["clip"])
    if len(acts) > 1: die("the clip file holds %d actions; pick one with --action: %s" % (len(acts), ", ".join(a.name for a in acts)[:1500]))
    lost = [b for b in BONE.values() if b not in src.data.bones]
    if lost: die("the clip is for another skeleton (missing %s); retarget it first" % ", ".join(lost))
    use(acts[0])
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
elif J["action"]:
    hit = [a for a in bpy.data.actions if J["action"] == a.name] or [a for a in bpy.data.actions if J["action"].lower() in a.name.lower()]
    if len(hit) != 1: die("action '%s' matches %d of: %s" % (J["action"], len(hit), ", ".join(a.name for a in bpy.data.actions)[:1500]))
    use(hit[0])

KEYS = [k for o in body if o.data.shape_keys for k in o.data.shape_keys.key_blocks[1:]]
cur = sc.frame_current
arm.data.pose_position = "REST"; sc.frame_set(cur)
drv = [o.data.shape_keys for o in body if o.data.shape_keys]
kv = [(k, k.mute) for k in KEYS]
for k in KEYS: k.mute = True                   # correctives and face keys are off on the rest body
REST = rings()[1]
for k, m in kv: k.mute = m
arm.data.pose_position = "POSE"

def grade(R):
    rows = []
    for (a, t), r in R.items():
        r0 = REST[(a, t)]; jn = (a[:-2], t) in JOINT
        if r0 is None: rows.append(dict(part=a, at=t, joint=jn, grade="unmeasured", why="no skin here at rest (removed under the clothes?)")); continue
        if r0["open"] and (a[:-2], t) not in ROOT: rows.append(dict(part=a, at=t, joint=jn, grade="unmeasured", why="loose clothing (skirt, robe, cape) or joined skin covers it")); continue
        if r is None: rows.append(dict(part=a, at=t, joint=jn, grade="unmeasured", why="no ring in the pose")); continue
        ka, kf = r["area"] / r0["area"], r["flat"] / r0["flat"]; k = min(ka, kf)
        rows.append(dict(part=a, at=t, joint=jn or r["open"], cut_open=r["open"], size_kept=round(ka, 2), roundness_kept=round(kf, 2), kept=round(k, 3), grade="green" if k >= .8 else "orange" if k >= .7 else "red"))
    return rows
def score(rows):                               # worst ring away from a joint first, then the joint rings
    return min([r["kept"] for r in rows if "kept" in r and not r["joint"]] or [9]), min([r["kept"] for r in rows if "kept" in r] or [9])

if J["frame"] is not None: frames = [J["frame"]]
elif ad.action:
    f0, f1 = (int(math.floor(x)) for x in ad.action.frame_range); step = max(1, math.ceil((f1 - f0 + 1) / J["samples"])); frames = list(range(f0, f1 + 1, step))
else: frames, f0, f1, step = [cur], cur, cur, 1
SC = {}
def at(f):
    sc.frame_set(f); V, R = rings(); g = grade(R); SC[f] = score(g); return V, R, g
for f in frames: at(f)
if len(frames) > 1 and step > 1:
    w = min(SC, key=SC.get)
    for f in range(max(f0, w - step + 1), min(f1, w + step - 1) + 1):
        if f not in SC: at(f)
best = min(SC, key=SC.get); V, R, rows = at(best)

# ---- hand over: vertices, edges, rings, the body's own left and up
off, E = 0, []
for (o, ow, e, *_), c in zip(SKIN, V): E.append(e + off); off += len(c)
ks = [k for k, r in R.items() if r is not None]
left = (head("upperarm_l") - head("upperarm_r")) if "upperarm_l" in BONE and "upperarm_r" in BONE else head("thigh_l") - head("thigh_r")
base = "upperarm" if J["limbs"] == "arms" else "thigh"
tip = "hand" if J["limbs"] == "arms" else "foot"
focus = np.array([head(BASE + s) for BASE in (base, NEXT[base], tip) for s in ("_l", "_r")])
np.savez(os.path.join(OUT, "data.npz"), V=np.concatenate(V), E=np.concatenate(E), left=left, focus=focus,
         **{"ring%d" % i: R[k]["pts"] for i, k in enumerate(ks)})
by = {(r["part"], r["at"]): r for r in rows}
for i, k in enumerate(ks): by[k]["ring"] = i
json.dump(dict(model=J["model"], clip=J["clip"], action=ad.action.name if ad.action else "", limbs=J["limbs"], frame=best, frames_checked=sorted(SC),
               bones=BONE, meshes=[o.name for o in body], materials=sorted({m.name for o in body for m in o.data.materials if m}), rings=rows), open(os.path.join(OUT, "rings.json"), "w"), indent=1)
print("TIME %d vertices, %d frames, %.0f s" % (sum(len(x[1]) for x in SKIN), len(SC), time.time() - T0)); print("RINGS-DONE", flush=True)
