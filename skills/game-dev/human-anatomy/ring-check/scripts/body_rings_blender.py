"""Runs inside Blender (started by body_rings.py). Whole-body ring test: arms, legs, stomach and chest, in hard test poses and in every clip of the file.
Each ring is drawn on the skin once, at rest, and then FOLLOWS that skin (same edges), so a folded or crowded joint can still be measured.
  size   = area inside the ring, posed / rest          across = the worst squeezed direction through the middle, posed / rest
Never saves the opened file. Writes data.npz + body_rings.json."""
import bpy, json, math, os, re, sys, time
import numpy as np
from mathutils import Vector
J = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); OUT = J["out"]; T0 = time.time()
TOOL = J["joint_check"]; src = open(TOOL, encoding="utf-8").read().split("\ntry:\n    check_model()")[0]   # posing helpers of the anatomy gate
sys.argv = ["x", "--", "model", J["model"], OUT, "--body", "human"]; JC = {"__file__": TOOL, "__name__": "jc"}; exec(compile(src, TOOL, "exec"), JC)
bpy.ops.wm.read_factory_settings(use_empty=True)
arm, meshes = JC["skinned"](JC["load"](J["model"]))
if arm is None: print("ERROR: no skinned model"); sys.exit(2)
skip = [x.strip().lower() for x in J["skip"].split(",") if x.strip()]
draw = [m for m in meshes if not re.search(r"_LOD[1-9]$|_lod[1-9]$", m.name)]
meas = [m for m in draw if not any(x in m.name.lower() for x in skip)]
for m in meshes:
    for x in list(m.modifiers):
        if x.type != "ARMATURE": m.modifiers.remove(x)
rig = JC["Rig"](arm, draw); arm.animation_data_create(); acts = sorted(bpy.data.actions, key=lambda a: a.name); arm.animation_data.action = None
for p in arm.pose.bones:
    for c in list(p.constraints): p.constraints.remove(c)
JC["clear"](rig); rig.facing()
if rig.fwd is None: print("ERROR: left/right or facing not readable"); sys.exit(2)
bones = arm.data.bones; REST = {b.name: arm.matrix_world @ b.matrix_local for b in bones}
names = [b.name for b in bones if b.use_deform]; bi = {n: i for i, n in enumerate(names)}

# ---- skin: rest points and top 4 weights
def grab(m):
    n = len(m.data.vertices); co = np.empty(n * 3); m.data.vertices.foreach_get("co", co); M = np.array(m.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    g = {x.index: bi.get(x.name) for x in m.vertex_groups}; I = np.zeros((n, 8), int); W = np.zeros((n, 8))
    for v in m.data.vertices:
        w = sorted(((x.weight, g[x.group]) for x in v.groups if g.get(x.group) is not None and x.weight > 0), reverse=True)[:8]
        for k, (a, b) in enumerate(w): W[v.index, k] = a; I[v.index, k] = b
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); e = np.empty(len(m.data.edges) * 2, np.int64); m.data.edges.foreach_get("vertices", e)
    return co, I, W, e.reshape(-1, 2)
G = [(m, *grab(m)) for m in draw]
def tris(m): m.data.calc_loop_triangles(); f = np.empty(len(m.data.loop_triangles) * 3, np.int64); m.data.loop_triangles.foreach_get("vertices", f); return f.reshape(-1, 3)
V0 = np.concatenate([g[1] for g in G]); BI = np.concatenate([g[2] for g in G]); BW = np.concatenate([g[3] for g in G]); off = np.cumsum([0] + [len(g[1]) for g in G])
E = np.concatenate([g[4] + o for g, o in zip(G, off)]); F = np.concatenate([tris(g[0]) + o for g, o in zip(G, off)]); FM = np.concatenate([np.full(len(tris(g[0])), i) for i, g in enumerate(G)]); ok = np.concatenate([np.full(len(g[1]), g[0] in meas) for g in G])
RI = np.array([np.array(REST[n].inverted()) for n in names])
def mats(): bpy.context.view_layer.update(); return np.array([np.array(arm.matrix_world @ arm.pose.bones[n].matrix) for n in names]) @ RI
def skin(M, idx=None):
    v, i, w = (V0, BI, BW) if idx is None else (V0[idx], BI[idx], BW[idx]); h = np.concatenate([v, np.ones((len(v), 1))], 1)
    return np.einsum("vk,vkab,vb->va", w, M[i][:, :, :3, :], h)

# ---- which part moves each point most
b = rig.b; PART = {}
for s in "lr":
    for r in ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot"):
        if b(r, s): PART[b(r, s)] = r + "_" + s
for n in ("pelvis", "neck", "head"): PART[b(n)] = n
for n in rig.r[("spine", "")]: PART[n] = "spine"
def owner(x):
    x = bones[x]
    while x and x.name not in PART: x = x.parent
    return PART[x.name] if x else ""
LAB = sorted(set(PART.values()) | {""}); own_b = np.array([LAB.index(owner(n)) for n in names]); W = np.zeros((len(V0), len(LAB)))
for k in range(8): np.add.at(W, (np.arange(len(V0)), own_b[BI[:, k]]), BW[:, k])
OWN = W.argmax(1); is_ = lambda *k: np.isin(OWN, [LAB.index(x) for x in k if x in LAB])

NB = 72; TH = np.arange(NB) * 2 * math.pi / NB
def make(P, n, mask, front):
    """ring at rest: outermost skin in 72 directions round P in the plane with normal n"""
    n = n / np.linalg.norm(n); u = front - n * (front @ n); u /= np.linalg.norm(u); v = np.cross(n, u); d = (V0 - P) @ n
    i, j = E[:, 0], E[:, 1]; k = (d[i] * d[j] < 0) & mask[i] & mask[j] & ok[i]; i, j = i[k], j[k]
    if len(i) < 8: return None
    t = d[i] / (d[i] - d[j]); X = V0[i] + (V0[j] - V0[i]) * t[:, None] - P; x, y = X @ u, X @ v
    x0, y0 = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2; ang = np.arctan2(y - y0, x - x0) % (2 * math.pi); r = np.hypot(x - x0, y - y0); q = (ang / (2 * math.pi) * NB).astype(int) % NB; pick = np.full(NB, -1)
    for a in range(NB):
        c = np.where(q == a)[0]
        if len(c): pick[a] = c[r[c].argmax()]
    full = pick >= 0; gap = max((len(g) for g in "".join("1" if f else "0" for f in np.concatenate([full, full])).split("1")), default=0)
    if gap > 12: return None                 # more than 60 degrees without skin: not a closed ring
    pick = pick[full]; return i[pick], j[pick], t[pick]
def points(r, V): i, j, t = r; return V[i] + (V[j] - V[i]) * t[:, None]
def loop(p):                                   # evenly spaced round the ring
    q = np.concatenate([p, p[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); return q, s
def measure(r, V):
    p = points(r, V); c = p.mean(0); N = np.cross(p - c, np.roll(p, -1, 0) - c).sum(0) / 2; a = np.linalg.norm(N); n = N / max(a, 1e-12)
    q = p - c; q = q - np.outer(q @ n, n); return a, q, n

# ---- rings: limbs by share of the bone, trunk by height between the crotch and the armpits
LIM = json.load(open(J["limits"], encoding="utf-8"))
def zone(k):
    p, t = k[0].split("_")[0], k[1]
    if p in ("chest", "stomach"): return p
    if p == "hips" or (p, t) in (("upperarm", .93), ("lowerarm", .07), ("thigh", .93), ("calf", .07)): return "fold"
    return "near" if (p, t) in (("upperarm", .2), ("upperarm", .8), ("lowerarm", .2), ("thigh", .3), ("thigh", .8), ("calf", .2)) else "middle"
H = lambda n: np.array(rig.rest[n]); fwd, right = np.array(rig.fwd), np.array(rig.right); RINGS = {}
for s in "lr":
    for r, nx, ts, near in (("upperarm", "lowerarm", (.2, .35, .5, .65, .8, .93), ("clavicle", "spine", "lowerarm")), ("lowerarm", "hand", (.07, .2, .35, .5, .65, .8), ("upperarm", "hand")),
                            ("thigh", "calf", (.3, .4, .5, .65, .8, .93), ("calf", "pelvis")), ("calf", "foot", (.07, .2, .35, .5, .65, .85), ("thigh", "foot"))):
        A, B = H(b(r, s)), H(b(nx, s)); L = np.linalg.norm(B - A); side = V0 @ right * (1 if s == "r" else -1) - (H(b("pelvis")) @ right) * (1 if s == "r" else -1)
        m = is_(r + "_" + s, *[x + "_" + s for x in near], *(near if near[-1] in ("pelvis",) else ("spine",) if r == "upperarm" else ())) & (np.linalg.norm(np.cross(V0 - A, (B - A) / L), axis=1) < .6 * L)
        if r in ("thigh", "calf"): m &= side > 0
        for t in ts: RINGS[(r + "_" + s, t)] = make(A + (B - A) * t, B - A, m, fwd) or (make(A + (B - A) * (t + .04), B - A, m, fwd) if t == .3 else None)
sp = rig.r[("spine", "")]; lo = H(b("thigh", "l"))[2] * .5 + H(b("thigh", "r"))[2] * .5; hi = H(b("upperarm", "l"))[2] * .5 + H(b("upperarm", "r"))[2] * .5; mid = H(b("pelvis")).copy()
tr = is_("pelvis", "spine", "clavicle_l", "clavicle_r", "thigh_l", "thigh_r", "neck")
TR = [("hips", .06), ("hips", .16), ("stomach", .27), ("stomach", .37), ("stomach", .47), ("chest", .58), ("chest", .67), ("chest", .76)]
for nme, t in TR:
    P = mid.copy(); P[2] = lo + (hi - lo) * t; RINGS[(nme, t)] = make(P, np.array([0, 0, 1.]), tr, fwd)
miss = ["%s %d%%" % (a, t * 100) for (a, t), r in RINGS.items() if r is None]; RINGS = {k: r for k, r in RINGS.items() if r is not None}; keys = list(RINGS)
use_ = np.unique(np.concatenate([np.concatenate(r[:2]) for r in RINGS.values()])); inv = np.full(len(V0), -1); inv[use_] = np.arange(len(use_)); LOC = {k: (inv[i], inv[j], t) for k, (i, j, t) in RINGS.items()}
R0 = {k: measure(r, V0) for k, r in RINGS.items()}
def across(q):                                 # length of the chord from each point through the middle
    a = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12); return np.linalg.norm(q, axis=1), (a @ a.T).argmin(1)
OPP = {k: across(R0[k][1])[1] for k in keys}
def row(k, V):
    a0, q0, _ = R0[k]; a, q, _ = measure(LOC[k], V); o = OPP[k]; d = np.linalg.norm(q - q[o], axis=1) / np.linalg.norm(q0 - q0[o], axis=1)
    fb = np.abs(q0 @ fwd); return a / a0, float(np.percentile(d, 5)), float(d[np.argsort(-fb)[:8]].mean()) if k[0] in ("hips", "stomach", "chest") else 1.0

# ---- poses
U = Vector((0, 0, 1)); turn, arm_to = JC["turn"], JC["arm_to"]; mv = {n: f for n, _, f in JC["movements"](rig)}; side_out = lambda s: rig.right if s == "r" else -rig.right
def spine(ax, deg): return lambda: [turn(rig, x, ax, deg / min(3, len(sp))) for x in sp[:3]]
def elbows(d): [turn(rig, b("lowerarm", s), JC["Rig"].flex_axis(rig, "lowerarm", s)[0], d) for s in "lr"]
def world_axis(s, ax): return ax
def legs(h, k):
    for s in "lr": turn(rig, b("thigh", s), rig.right, h)
    for s in "lr":
        P = arm.pose.bones; M = (rig.W @ P[b("calf", s)].matrix).to_3x3() @ (rig.W @ bones[b("calf", s)].matrix_local).to_3x3().inverted(); turn(rig, b("calf", s), (M @ rig.flex_axis("calf", s)[0]).normalized(), k)
def elbow_live(d):
    for s in "lr":
        P = arm.pose.bones; M = (rig.W @ P[b("lowerarm", s)].matrix).to_3x3() @ (rig.W @ bones[b("lowerarm", s)].matrix_local).to_3x3().inverted(); turn(rig, b("lowerarm", s), (M @ rig.flex_axis("lowerarm", s)[0]).normalized(), d)
POSES = [("arms down", lambda: mv["shoulder_down"](1)), ("arms forward", lambda: mv["shoulder_forward"](1)), ("arms to the side", lambda: mv["shoulder_side"](1)), ("arms overhead", lambda: mv["shoulder_overhead"](1)),
         ("elbows 90", lambda: elbow_live(90)), ("elbows 135", lambda: elbow_live(135)), ("hands behind head", lambda: (mv["shoulder_up"](1), elbow_live(125))), ("forearm roll", lambda: mv["forearm_roll"](1)),
         ("bend forward 60", spine(rig.right, -60)), ("bend back 25", spine(rig.right, 25)), ("bend side 30", spine(rig.fwd, 30)), ("twist 45", spine(U, 45)), ("sit", lambda: legs(90, 90)), ("deep squat", lambda: (legs(110, 130), spine(rig.right, -25)())), ("leg back", lambda: mv["hip_back"](1)), ("legs apart", lambda: mv["hip_side"](1))]
RES, STORE = [], {}
def take(name, frame):
    M = mats(); V = skin(M, use_); RES.append((name, frame, [row(k, V) for k in keys])); return M
KEEP = {}
for n, f in POSES: JC["clear"](rig); f(); KEEP[(n, -1)] = take(n, -1)
JC["clear"](rig)
for a in acts:
    ad = arm.animation_data; ad.action = a
    if getattr(a, "slots", None) and not ad.action_slot and len(a.slots): ad.action_slot = a.slots[0]
    f0, f1 = map(int, a.frame_range); st = max(1, math.ceil((f1 - f0 + 1) / J["samples"]))
    for f in range(f0, f1 + 1, st): bpy.context.scene.frame_set(f); KEEP[(a.name, f)] = take(a.name, f)
D = np.array([r for _, _, r in RES])            # samples x rings x (size, across, front-back)
json.dump(dict(model=J["model"], keys=[list(k) for k in keys], zones=[zone(k) for k in keys], samples=[[n, f] for n, f, _ in RES], poses=[n for n, _ in POSES], clips=[a.name for a in acts], unmeasured=miss, meshes=[m.name for m in draw], seconds=round(time.time() - T0)), open(os.path.join(OUT, "body_rings.json"), "w"), indent=1)
# full posed body for the pictures: hard poses always, and the worst sample of each trunk/limb group
worst = {}
for gname in ("arm", "thigh|calf", "hips|stomach|chest"):
    c = [i for i, k in enumerate(keys) if re.search(gname, k[0])]; s = (D[:, c, :2].min(2) / np.array([LIM[zone(keys[i])]["red"] for i in c])).min(1)
    for lab, rng in (("pose", range(len(POSES))), ("clip", range(len(POSES), len(RES)))):
        rng = list(rng)
        if rng: worst[gname + "|" + lab] = rng[int(s[rng].argmin())]
pic = sorted(set(worst.values())); np.savez(os.path.join(OUT, "data.npz"), D=D, E=E, F=F, FM=FM, V0=V0, fwd=fwd, right=right, pic=np.array(pic), wk=np.array(list(worst)), wv=np.array(list(worst.values())), measured=ok,
    **{"M%d" % s: skin(KEEP[(RES[s][0], RES[s][1])]).astype(np.float32) for s in pic}, **{"r%d_%d" % (n, c): np.array(RINGS[k][c]) for n, k in enumerate(keys) for c in range(3)})
print("BODY-RINGS-DONE %d samples, %d rings, %.0f s" % (len(RES), len(keys), time.time() - T0), flush=True)
