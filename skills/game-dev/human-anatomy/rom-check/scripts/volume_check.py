"""Body volume and roundness report (runs inside Blender). REPORT ONLY while it is being calibrated: it fails nobody.

  blender -b -P volume_check.py -- <rig file> <out folder> [--clips a.fbx b.fbx ...] [--every 3]

Cuts the skin into rings across every limb bone and the torso and measures each ring:
  circ   hull perimeter / body height        (how thick the limb is)
  flat   narrowest width / widest width      (1 = round, 0.3 = a slab)
  round  4*pi*area / perimeter^2 of the hull (1 = circle)
  sides  corners of the hull                 (6 = a hexagon limb)
Then poses the body through the joint check's range-of-motion moves (and clips, if given) and reports how much
each ring keeps of its rest area and flatness. Writes <out>/volume.json.
Shares the rig reading of joint_check.py (bone roles, sides, facing), so both checks agree on which bone is which.
"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:]
RIGF, OUTD = ARGS[0], ARGS[1]
CLIPS = ARGS[ARGS.index("--clips") + 1:] if "--clips" in ARGS else []
CLIPS = [c for c in CLIPS if not c.startswith("--")]
EVERY = int(ARGS[ARGS.index("--every") + 1]) if "--every" in ARGS else 3
# reuse joint_check's loading, roles, Rig, Skin and the range-of-motion moves (the part before its checks)
src = open(os.path.join(HERE, "joint_check.py"), encoding="utf-8").read()
sys.argv = ["blender", "--", "model", RIGF, OUTD, "--body", "human"]
exec(compile(src[:src.index("def check_model():")], "joint_check.py", "exec"))
os.makedirs(OUTD, exist_ok=True)

STATIONS = (0.15, 0.35, 0.5, 0.65, 0.85)
LIMBS = ("upperarm", "lowerarm", "thigh", "calf")


def hull2(P):
    P = sorted(set(map(tuple, np.round(P, 6))))
    if len(P) < 3: return np.array(P)
    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    lo, up = half(P), half(P[::-1])
    return np.array(lo[:-1] + up[:-1])


def ring_stats(pts2):
    H = hull2(pts2)
    if len(H) < 5: return None
    e = np.roll(H, -1, 0) - H; per = float(np.linalg.norm(e, axis=1).sum())
    area = float(0.5 * abs((H[:, 0] * np.roll(H[:, 1], -1) - np.roll(H[:, 0], -1) * H[:, 1]).sum()))
    ws = []
    for a in np.radians(np.arange(0, 180, 5)):
        ws.append(np.ptp(H @ np.array([math.cos(a), math.sin(a)])))
    # corners: merge hull points closer than 3% of the perimeter, count what is left
    keep = [H[0]]
    for p in H[1:]:
        if np.linalg.norm(p - keep[-1]) > per * 0.03: keep.append(p)
    turn = []
    K = np.array(keep)
    for i in range(len(K)):
        a, b = K[i] - K[i - 1], K[(i + 1) % len(K)] - K[i]
        if np.linalg.norm(a) > 0 and np.linalg.norm(b) > 0:
            turn.append(math.degrees(math.acos(max(-1, min(1, a @ b / np.linalg.norm(a) / np.linalg.norm(b))))))
    return {"per": per, "area": area, "flat": float(min(ws) / max(max(ws), 1e-9)), "round": float(4 * math.pi * area / max(per * per, 1e-12)),
            "sides": len(K), "sharp": float(max(turn) if turn else 0)}


class Rings:
    def __init__(s, rig, skin):
        s.rig, s.skin = rig, skin
        dom, base = [], 0
        for m in rig.meshes:  # main bone of every vertex
            gi = {g.index: g.name for g in m.vertex_groups}
            for v in m.data.vertices:
                w = max(v.groups, key=lambda g: g.weight, default=None); dom.append(gi.get(w.group) if w else None)
        s.dom = np.array(dom, dtype=object)
        s.H = rig.height
        s.defs = []  # (name, start bone, end bone or None, t, family mask, twin bone)
        A = rig.arm.data.bones
        def fam(*names):
            keep = set()
            for n in names:
                if not n: continue
                keep.add(n)
                for b in A[n].children:
                    if "twist" in b.name.lower(): keep.add(b.name)
            return np.isin(s.dom, list(keep))
        nxt = {"upperarm": "lowerarm", "lowerarm": "hand", "thigh": "calf", "calf": "foot"}
        for sd in "lr":
            for role in LIMBS:
                a, b = rig.b(role, sd), rig.b(nxt[role], sd)
                if not (a and b): continue
                par = A[a].parent.name if A[a].parent and role in ("upperarm", "lowerarm", "calf") else None
                twin = rig.b(role, "r" if sd == "l" else "l") if role in ("thigh", "calf") else None
                for t in STATIONS:  # the parent's skin only at the top ring, the child's only at the bottom one:
                    m = fam(par if t <= 0.15 else None, a, b if t >= 0.85 else None)  # a folded elbow puts the forearm in mid rings
                    s.defs.append(("%s_%s_%02d" % (role, sd, int(t * 100)), a, b, t, m, twin))
        sp = [x for x in rig.r.get(("spine", ""), [])] + [x for x in (rig.b("neck"),) if x]
        chain = ([rig.b("pelvis")] if rig.b("pelvis") else []) + sp
        allbody = np.isin(s.dom, [n for n in chain if n] + [rig.b("head")] if rig.b("head") else [n for n in chain if n])
        for i in range(len(chain) - 1):
            nm = "neck" if chain[i] == rig.b("neck") else "torso%d" % i
            for t in (0.5,): s.defs.append(("%s_%02d" % (nm, int(t * 100)), chain[i], chain[i + 1], t, allbody, None))
        s.rest = s.measure(rest=True)

    def frame(s, a, b, t, posed):
        P = s.rig.arm.pose.bones
        hd = lambda n: np.array(s.rig.W @ P[n].head) if posed else np.array(s.rig.rest[n])
        h0, h1 = hd(a), hd(b)
        d = h1 - h0; L = np.linalg.norm(d); d = d / max(L, 1e-9)
        return h0 + d * L * t, d, L

    def measure(s, rest=False, co=None):
        co = s.skin.rest if rest else co
        E = s.skin.edges; out = {}
        for name, a, b, t, m, twin in s.defs:
            c, d, L = s.frame(a, b, t, not rest)
            sv = (co - c) @ d
            e = E[(sv[E[:, 0]] * sv[E[:, 1]] < 0) & m[E[:, 0]] & m[E[:, 1]]]
            if len(e) < 6: continue
            s0, s1 = sv[e[:, 0]], sv[e[:, 1]]; p = co[e[:, 0]] + (co[e[:, 1]] - co[e[:, 0]]) * (s0 / (s0 - s1))[:, None]
            off = p - c - np.outer((p - c) @ d, d); r = np.linalg.norm(off, axis=1)
            keep = r < s.H * (0.16 if name.startswith(("torso", "neck")) else 0.09)
            if twin:  # legs: drop the other leg
                ct, dt, _ = s.frame(twin, s.rig.b({"thigh": "calf", "calf": "foot"}[name.split("_")[0]], "r" if "_l_" in name else "l"), t, not rest)
                o2 = p - ct - np.outer((p - ct) @ dt, dt); keep &= r < np.linalg.norm(o2, axis=1)
            p = off[keep]
            if len(p) < 6: continue
            u = np.cross(d, [0, 0, 1.0]); u = u if np.linalg.norm(u) > 0.3 else np.cross(d, [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
            st = ring_stats(np.c_[p @ u, p @ v])
            if st: st["circ"] = st["per"] / s.H; out[name] = st
        return out


def compare(rest, now, label, worst):
    for k, r in rest.items():
        n = now.get(k)
        if not n: continue
        ar, fl = n["area"] / max(r["area"], 1e-12), n["flat"] / max(r["flat"], 1e-9)
        w = worst.setdefault(k, {"area_min": 9, "area_max": 0, "flat_min": 9, "at": {}})
        if ar < w["area_min"]: w["area_min"] = ar; w["at"]["area_min"] = label
        if ar > w["area_max"]: w["area_max"] = ar; w["at"]["area_max"] = label
        if fl < w["flat_min"]: w["flat_min"] = fl; w["at"]["flat_min"] = label


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm, meshes = skinned(load(RIGF))
    if arm.animation_data: arm.animation_data_clear()
    arm.data.pose_position = "POSE"
    for p in arm.pose.bones:
        for c in list(p.constraints): p.constraints.remove(c)
    for m in meshes:
        for x in list(m.modifiers):
            if x.type != "ARMATURE": m.modifiers.remove(x)
        if m.data.shape_keys: m.shape_key_clear()
    rig = Rig(arm, meshes); clear(rig); rig.facing(); skin = Skin(rig); R = Rings(rig, skin)
    rep = {"file": RIGF, "height": rig.height, "rest": R.rest, "moves": {}, "clips": {}}
    sh = [rig.b("upperarm", x) for x in "lr"]
    if all(sh): rep["shoulder_width"] = float((rig.rest[sh[0]] - rig.rest[sh[1]]).length / rig.height)
    for name, bones, fn in movements(rig):
        w = {}
        for k in (0.5, 1.0):
            clear(rig); fn(k); compare(R.rest, R.measure(co=skin.read()), "%s %d%%" % (name, k * 100), w)
        rep["moves"][name] = w
    clear(rig)
    for cf in CLIPS:
        had = set(bpy.data.objects); objs = load(cf); a2 = next((o for o in objs if o.type == "ARMATURE"), None)
        act = a2.animation_data.action if a2 and a2.animation_data else None
        if not act: rep["clips"][os.path.basename(cf)] = "no action"; continue
        if not rig.arm.animation_data: rig.arm.animation_data_create()
        rig.arm.animation_data.action = act
        if hasattr(rig.arm.animation_data, "action_slot") and act.slots: rig.arm.animation_data.action_slot = act.slots[0]
        f0, f1 = (int(round(x)) for x in act.frame_range); w = {}
        for f in range(f0, f1 + 1, EVERY):
            bpy.context.scene.frame_set(f); compare(R.rest, R.measure(co=skin.read()), "frame %d" % f, w)
        rep["clips"][os.path.basename(cf)] = w
        rig.arm.animation_data.action = None
        for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    json.dump(rep, open(os.path.join(OUTD, "volume.json"), "w", encoding="utf-8"), indent=1)
    print("VOLUME-DONE", len(R.rest), "rings")


try:
    main()
except Exception:
    import traceback; traceback.print_exc(); print("VOLUME-CRASH")
