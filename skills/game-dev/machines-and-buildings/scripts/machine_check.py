"""Do a machine's parts stay joined in every pose? Reads only, never saves the file.
blender -b --factory-startup -P machine_check.py -- <model.blend|fbx|glb> [--joints joints.json] [--gap 1.0] [--out report.json]
blender -b --factory-startup -P machine_check.py -- --selftest
joints.json (all optional): {"joints": {"arm": {"axis": "X", "min": -90, "max": 45}}, "pistons": [["sleeve_bone","rod_bone"]],
  "soft": ["hose_01"], "touch": [["fender","wheel"]]}.  Without "joints", every bone turns 30 degrees both ways on its three axes.
Lines: GAP part leaves its parent | CLASH parts that are not neighbours cross | ROD-OUT | SOFT blended weights on a hard part.
--gap: largest open space allowed, in % of the machine's size (default 1.0). Last line: MACHINE OK or MACHINE FAIL. Exit code 0 / 1."""
import bpy, sys, os, json, math, itertools
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def opt(k, d=None): return A[A.index(k)+1] if k in A else d
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); e = f.lower().rsplit(".",1)[-1]
    if e == "blend": bpy.ops.wm.open_mainfile(filepath=f, use_scripts=False)
    elif e == "fbx": bpy.ops.import_scene.fbx(filepath=f)
    elif e in ("glb","gltf"): bpy.ops.import_scene.gltf(filepath=f)
    else: raise SystemExit("ERROR: use a .blend, .fbx or .glb file")
def parts(arm, soft):
    """triangles per bone in the bone's own space, and hard parts with blended weights"""
    P, blended = {}, {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        mod = [m for m in o.modifiers if m.type == "ARMATURE" and m.object == arm]
        to_arm = arm.matrix_world.inverted() @ o.matrix_world; o.data.calc_loop_triangles(); names = {g.index: g.name for g in o.vertex_groups}
        own = []
        for v in o.data.vertices:
            if mod:
                w = sorted(((g.weight, names[g.group]) for g in v.groups if g.weight > .01 and names.get(g.group) in arm.data.bones), reverse=True); b = w[0][1] if w else None
                if len(w) > 1 and w[0][0] < .98*sum(x[0] for x in w) and b not in soft: blended[b] = blended.get(b,0)+1
            else: b = o.parent_bone if o.parent == arm and o.parent_type == "BONE" else None
            own.append(b)
        for t in o.data.loop_triangles:
            b = own[t.vertices[0]]
            if b is None: continue
            inv = arm.data.bones[b].matrix_local.inverted() @ to_arm; V, T = P.setdefault(b, ([],[])); n = len(V)
            V += [inv @ o.data.vertices[i].co for i in t.vertices]; T.append((n,n+1,n+2))
    return P, blended
def check(arm, cfg, gap_pc):
    soft = set(cfg.get("soft",[])); P, blended = parts(arm, soft); bones = arm.data.bones; found = {}
    for b, n in blended.items(): found[("SOFT",b,"")] = (n, "rest")
    allv = [bones[b].matrix_local @ v for b,(V,_) in P.items() for v in V]
    if not allv: raise SystemExit("ERROR: no mesh is attached to the armature's bones")
    size = max(max(v[i] for v in allv)-min(v[i] for v in allv) for i in range(3)); tol = size*gap_pc/100
    def up(b):
        p = bones[b].parent
        while p and p.name not in P: p = p.parent
        return p.name if p else None
    par = {b: up(b) for b in P}; pist = [tuple(x) for x in cfg.get("pistons",[])]; near = {frozenset((b,p)) for b,p in par.items() if p}
    near |= {frozenset(x) for x in cfg.get("touch",[])} | {frozenset(x) for x in pist}
    for s,r in pist: near |= {frozenset((s,par.get(r))), frozenset((r,par.get(s)))}
    J = cfg.get("joints") or {b.name: [{"axis":a,"min":-30,"max":30} for a in "XYZ"] for b in bones if b.parent}
    J = {b: (v if isinstance(v,list) else [v]) for b,v in J.items() if b in arm.pose.bones}
    miss = [b for b in (cfg.get("joints") or {}) if b not in arm.pose.bones] + [b for x in pist for b in x if b not in P]
    if miss: raise SystemExit("ERROR: not found in the model: "+", ".join(miss))
    poses = [("rest",{})]
    for b, L in J.items():
        for j in L: poses += [(f"{b} {j['axis']}{round(j['min']+(j['max']-j['min'])*k)}", {b:(j["axis"], j["min"]+(j["max"]-j["min"])*k)}) for k in (0,.25,.5,.75,1)]
    one = {b: L[0] for b,L in J.items()}
    for a,b in list(itertools.combinations(one,2))[:150]:
        for ka,kb in itertools.product(("min","max"),repeat=2): poses.append((f"{a} {ka} + {b} {kb}", {a:(one[a]["axis"],one[a][ka]), b:(one[b]["axis"],one[b][kb])}))
    names = list(P)
    for pb in arm.pose.bones: pb.rotation_mode = "XYZ"
    for label, rot in poses:
        for pb in arm.pose.bones: pb.rotation_euler = (0,0,0)
        for b,(ax,deg) in rot.items(): arm.pose.bones[b].rotation_euler["XYZ".index(ax)] = math.radians(deg)
        bpy.context.view_layer.update(); ev = arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
        W = {b: [ev.pose.bones[b].matrix @ v for v in P[b][0]] for b in names}; tree = {b: BVHTree.FromPolygons(W[b], P[b][1]) for b in names}
        def note(k, val):
            if k not in found or val > found[k][0]: found[k] = (val, label)
        for b in names:
            p = par[b]
            if p and b not in soft and not tree[b].overlap(tree[p]):
                d = min(min(tree[p].find_nearest(v)[3] for v in W[b]), min(tree[b].find_nearest(v)[3] for v in W[p]))
                if d > tol: note(("GAP",b,p), d/size*100)
        for a,b in itertools.combinations(names,2):
            if frozenset((a,b)) in near or a in soft or b in soft: continue
            n = len(tree[a].overlap(tree[b]))
            if n: note(("CLASH",a,b), n)
        for s,r in pist:
            u = ev.pose.bones[r].head-ev.pose.bones[s].head; u.normalize(); S = [v@u for v in W[s]]; R = [v@u for v in W[r]]
            inside = (min(max(S),max(R))-max(min(S),min(R)))/(max(R)-min(R))
            if inside < .2: note(("ROD-OUT",r,s), 1-inside)
    return found, len(poses), len(names)
def show(found, np, n):
    txt = {"GAP":"{a} is open to {b} by {v:.1f}% of the machine's size","CLASH":"{a} goes through {b} ({v} faces)","ROD-OUT":"{a} leaves its sleeve {b}","SOFT":"{a} has {v} points with blended weights; hard parts need one bone, weight 1"}
    for (k,a,b),(v,l) in sorted(found.items()): print(f"{k:8}", txt[k].format(a=a,b=b,v=v), f"[worst pose: {l}]")
    print(f"checked {n} parts in {np} poses"); print("MACHINE OK" if not found else f"MACHINE FAIL: {len(found)} finding(s)", flush=True)
def selftest():
    def make(kind):
        bpy.ops.wm.read_factory_settings(use_empty=True); ad = bpy.data.armatures.new("a"); arm = bpy.data.objects.new("a",ad); bpy.context.scene.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); z = 1.0 if kind != "gap" else 1.25
        for n,h,t,p in (("base",(0,0,0),(0,0,1),None),("arm",(0,0,z),(1,0,z),"base"),("sleeve",(-.5,0,.4),(-.5,0,.5),"base"),("rod",(-.3,0,1),(-.3,0,1.1),"arm")):
            e = ad.edit_bones.new(n); e.head, e.tail = h,t; e.parent = ad.edit_bones[p] if p else None
        bpy.ops.object.mode_set(mode="OBJECT")
        for a,b in (("sleeve","rod"),("rod","sleeve")):
            c = arm.pose.bones[a].constraints.new("DAMPED_TRACK"); c.target = arm; c.subtarget = b; c.track_axis = "TRACK_Y"
        bpy.context.view_layer.update()
        def cube(n,lo,hi,bone,blend=None):
            v = [(x,y,q) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for q in (lo[2],hi[2])]; f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
            me = bpy.data.meshes.new(n); me.from_pydata(v,[],f); o = bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
            g = o.vertex_groups.new(name=bone); g.add(range(8), .5 if blend else 1, "REPLACE")
            if blend: o.vertex_groups.new(name=blend).add(range(8), .5, "REPLACE")
            o.modifiers.new("a","ARMATURE").object = arm
        cube("base",(-.1,-.1,0),(.1,.1,1.05),"base"); cube("bracket",(-.55,-.06,.36),(.05,.06,.42),"base"); y = .04
        cube("arm",(-.4,-y,1.0-.04) if kind != "gap" else (.35,-y,1.2),(1,y,1.04) if kind != "gap" else (1,y,1.3),"arm","base" if kind == "soft" else None)
        for b,lo,hi in (("sleeve",-.02,.42),("rod",-.02,.50 if kind != "rod" else .12)):   # part along the bone's own Y
            bn = ad.bones[b]; ev = arm.pose.bones[b].matrix; w = .04 if b == "sleeve" else .02; M = bn.matrix_local
            v = [M@Vector((x,q,k)) for x in (-w,w) for q in (lo,hi) for k in (-w,w)]; f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
            me = bpy.data.meshes.new(b); me.from_pydata(v,[],f); o = bpy.data.objects.new(b,me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.new(name=b).add(range(8),1,"REPLACE"); o.modifiers.new("a","ARMATURE").object = arm
        return arm
    bad = 0
    for kind, want in (("good",None),("gap","GAP"),("rod","ROD-OUT"),("soft","SOFT"),("clash","CLASH")):
        arm = make(kind); m = arm.data.bones["arm"].matrix_local.to_3x3(); ax = max("XYZ", key=lambda a: abs(m.col["XYZ".index(a)].y))
        cfg = {"joints":{"arm":{"axis":ax,"min":-20,"max":20}},"pistons":[["sleeve","rod"]],"touch":[["sleeve","base"]]}
        if kind == "clash":
            bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); e = arm.data.edit_bones.new("tank"); e.head,e.tail = (.6,0,.9),(.6,0,1.1); e.parent = arm.data.edit_bones["base"]; bpy.ops.object.mode_set(mode="OBJECT")
            v = [(x,y,q) for x in (.05,.7) for y in (-.1,.1) for q in (.7,.93)]; me = bpy.data.meshes.new("t"); me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o = bpy.data.objects.new("t",me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.new(name="tank").add(range(8),1,"REPLACE"); o.modifiers.new("a","ARMATURE").object = arm
            cfg["touch"].append(["tank","base"])
        found, np, n = check(arm, cfg, 1.0); kinds = {k[0] for k in found}; ok = (not kinds) if want is None else want in kinds
        if kind == "clash": ok = ok and any("tank" in k for k in found)
        bad += not ok; print("PASS" if ok else "FAILED", kind, "->", sorted(found.items()), flush=True)
    print("SELFTEST OK" if not bad else f"SELFTEST FAIL {bad}", flush=True); return bad
if "--selftest" in A: os._exit(1 if selftest() else 0)
if not A: print(__doc__); os._exit(1)
try:
    load(os.path.abspath(A[0])); arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if not arms: raise SystemExit("ERROR: no armature in the file")
    arm = max(arms, key=lambda a: len(a.data.bones)); cfg = json.load(open(opt("--joints"),encoding="utf-8")) if opt("--joints") else {}
    f, np, n = check(arm, cfg, float(opt("--gap",1.0))); show(f, np, n)
    if opt("--out"): json.dump([dict(kind=k[0],part=k[1],other=k[2],value=round(v[0],3),pose=v[1]) for k,v in f.items()], open(opt("--out"),"w"), indent=1)
    sys.stdout.flush(); os._exit(1 if f else 0)
except SystemExit as e: print(e, flush=True); os._exit(2)
except Exception: import traceback; traceback.print_exc(); sys.stderr.flush(); print("ERROR: the check itself stopped", flush=True); os._exit(2)
