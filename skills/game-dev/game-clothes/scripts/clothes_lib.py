"""clothes_lib: rigged game clothes that bend with the body (Blender 4.x / 5.x, bpy + bmesh).

The method that worked on ExampleGame (Nov-Dec 2026, accepted): every garment is made FROM the rigged body, so it
keeps the body's skin weights and moves with it. Nothing is a floating primitive.

    ctx = Ctx(body_obj, armature_obj)              # rest pose, applied scale, metres
    shirt = ctx.layer("Shirt", cuts=[...], offset=0.008, mat="M_Shirt", smooth=8)
    coat  = ctx.layer("Coat",  cuts=[...], offset=0.020, mat="M_Coat", smooth=16, thick=0.006,
                      over=("Shirt",), over_gap=0.006, shape=ctx.sleeve_ease)
    ctx.elbow_folds(coat)
    ctx.trim_covered("Shirt", "Coat")              # under-layer faces the outer layer hides: gone
    hat = ctx.rigid("Hat", bm, "M_Felt", "Head")   # stiff props: one bone, weight 1
    ctx.hide_body()                                # body faces under cloth: deleted (no poke-through)
    ctx.uv_by_area(["Shirt", "Coat"])              # 1 UV unit = 10 cm, so tiling cloth maps match in size

Cut functions: f(co) -> float. The mesh is split along f = 0 and the f < 0 side is deleted. Combine with max/min.
All numbers are metres in the body's rest pose (T or A pose). Measure your own body with ctx.landmarks().
Bone names default to the UE / Quaternius UBC skeleton (pelvis, spine_0x, neck_01, Head, clavicle_l, upperarm_l,
lowerarm_l, hand_l, thigh_l, calf_l, foot_l); pass bone_map= to Ctx for another rig.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def log(*a):
    print("[clothes]", *a, flush=True)


def set_action(arm, action):
    """Blender 4.4+ / 5.x slotted actions: assigning .action alone plays nothing; the slot must be set too."""
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = action
    if action is None:                          # back to rest: an unassigned action leaves its last pose behind
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix()
    elif hasattr(ad, "action_slot") and getattr(action, "slots", None):
        if ad.action_slot is None:
            ad.action_slot = action.slots[0]


def sstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def smoothstep(e0, e1, x):
    return sstep((x - e0) / (e1 - e0))


DEFAULT_CLASSES = (  # (prefix, class) checked in order
    ("Head", "head"), ("neck", "neck"), ("spine", "torso"), ("pelvis", "torso"), ("clavicle", "torso"),
    ("upperarm", "arm"), ("lowerarm", "arm"), ("hand", "hand"), ("index", "hand"), ("middle", "hand"),
    ("ring", "hand"), ("pinky", "hand"), ("thumb", "hand"), ("thigh", "thigh"), ("calf", "calf"),
    ("foot", "foot"), ("ball", "foot"))


# ---------------------------------------------------------------------------------------------- bmesh helpers
def bm_cut(bm, f):
    """Split the mesh along f(co) = 0 with new edges exactly on the curve, delete the f < 0 side.
    Clean implicit cuts give straight hems, lapels and necklines instead of a jagged face-by-face edge."""
    val = {v: f(v.co) for v in bm.verts}
    cross = [e for e in bm.edges if (val[e.verts[0]] < 0) != (val[e.verts[1]] < 0)]
    new = set()
    for e in cross:
        a, b = e.verts
        fa, fb = val[a], val[b]
        t = min(0.999, max(0.001, fa / (fa - fb)))
        _, nv = bmesh.utils.edge_split(e, a, t)
        val[nv] = 0.0
        new.add(nv)
    for fc in {fc for v in new for fc in v.link_faces}:
        if fc.is_valid:
            vs = [v for v in fc.verts if v in new]
            if len(vs) == 2:
                bmesh.ops.connect_verts(bm, verts=vs)
    dead = [fc for fc in bm.faces if f(fc.calc_center_median()) < 0]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def bvh_of_bm(bm):
    bm.normal_update()
    return BVHTree.FromBMesh(bm)


def bvh_of_obj(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    t = bvh_of_bm(bm)
    bm.free()
    return t


def push_out(bm, bvh, gap, reach=1.0):
    """Every vertex at least `gap` outside the surface (along its nearest-point normal)."""
    for v in bm.verts:
        hit = bvh.find_nearest(v.co, reach)
        if hit[0] is None:
            continue
        d = (v.co - hit[0]).dot(hit[1])
        if d < gap:
            v.co += hit[1] * (gap - d)


def relax_boundary(bm, iters=6):
    """Hem lines: relax each open-edge vertex along its two edge neighbours, so a cut reads as a sewn hem,
    not a torn edge that follows the body's triangles."""
    bnd = [v for v in bm.verts if v.is_boundary]
    for _ in range(iters):
        new_co = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new_co[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, c in new_co.items():
            v.co = c


def solidify_apply(ob, thick, offset=-1.0, rim=True, mat_offset=0):
    md = ob.modifiers.new("thick", "SOLIDIFY")
    md.thickness = thick
    md.offset = offset
    md.use_rim = rim
    if mat_offset:
        md.material_offset = mat_offset          # lining colour on the inside
        md.material_offset_rim = 0
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier="thick")


def smooth_shade(ob, angle_deg=50):
    for p in ob.data.polygons:
        p.use_smooth = True
    try:   # 4.1+: smooth by angle
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle_deg))
    except Exception:
        pass


def loose_islands(ob):
    """Face-index lists of each connected piece."""
    me = ob.data
    parent = list(range(len(me.vertices)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in me.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b:
            parent[a] = b
    isl = {}
    for p in me.polygons:
        isl.setdefault(find(p.vertices[0]), []).append(p.index)
    return list(isl.values())


# ---------------------------------------------------------------------------------------------- weights
def get_weights(ob):
    gi = {g.index: g.name for g in ob.vertex_groups}
    return [{gi[g.group]: g.weight for g in v.groups} for v in ob.data.vertices]


def set_weights(ob, W, max_influences=4, min_w=2e-3):
    """Replace all groups. Keeps the strongest `max_influences` per vertex (UE default 4..8), normalised."""
    ob.vertex_groups.clear()
    groups = {}
    for i, w in enumerate(W):
        items = sorted(((k, x) for k, x in w.items() if x > 0), key=lambda kv: -kv[1])[:max_influences]
        tot = sum(x for _, x in items) or 1.0
        for nm, x in items:
            if x / tot < min_w:
                continue
            if nm not in groups:
                groups[nm] = ob.vertex_groups.new(name=nm)
            groups[nm].add([i], x / tot, "REPLACE")


def smooth_weights(ob, iters=8, mask=None):
    """Graph-Laplacian smoothing of the weights along the garment's own edges. 8 passes on a coat took out the
    hard clavicle/upperarm step that wrung the shoulder. mask(co) -> 0..1 limits where it applies."""
    W = get_weights(ob)
    adj = [[] for _ in W]
    for e in ob.data.edges:
        a, b = e.vertices
        adj[a].append(b)
        adj[b].append(a)
    m = [1.0 if mask is None else mask(v.co) for v in ob.data.vertices]
    for _ in range(iters):
        nw = []
        for i, w in enumerate(W):
            if not adj[i] or m[i] <= 0:
                nw.append(w)
                continue
            k = 0.5 * m[i]
            acc = {a: x * (1 - k) for a, x in w.items()}
            for j in adj[i]:
                for a, x in W[j].items():
                    acc[a] = acc.get(a, 0.0) + x * k / len(adj[i])
            nw.append(acc)
        W = nw
    set_weights(ob, W)


class WeightSource:
    """Weights sampled from a skinned source mesh at any point: inverse-distance blend over the corners of the
    nearest face. Use the BODY for every garment (layers then move together), or a finished garment for pieces that
    sit on it (epaulettes, buttons, pockets take the coat's weights, never their own)."""

    def __init__(self, src):
        me = src.data
        self.names = {g.index: g.name for g in src.vertex_groups}
        self.vw = [{self.names[g.group]: g.weight for g in v.groups} for v in me.vertices]
        self.cos = [v.co.copy() for v in me.vertices]
        self.polys = [p.vertices[:] for p in me.polygons]
        self.tree = BVHTree.FromPolygons(self.cos, self.polys)

    def at(self, p):
        loc, n, fi, d = self.tree.find_nearest(p)
        if loc is None:
            return {}
        acc, tot = {}, 0.0
        for vi in self.polys[fi]:
            w = 1.0 / (1e-4 + (self.cos[vi] - loc).length)
            tot += w
            for k, x in self.vw[vi].items():
                acc[k] = acc.get(k, 0.0) + w * x
        return {k: x / tot for k, x in acc.items()}

    def apply(self, ob):
        set_weights(ob, [self.at(v.co) for v in ob.data.vertices])


def weights_knn(dst, srcs, k=6, bones_filter=None):
    """dst takes the inverse-square-distance blend of the k nearest vertices of the source objects."""
    pts, groups = [], []
    for so in srcs:
        gi = {g.index: g.name for g in so.vertex_groups}
        for v in so.data.vertices:
            pts.append(v.co.copy())
            groups.append({gi[g.group]: g.weight for g in v.groups})
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    W = []
    for v in dst.data.vertices:
        acc = {}
        for (_, i, d) in kd.find_n(v.co, k):
            w = 1.0 / max(d, 1e-4) ** 2
            for n, gw in groups[i].items():
                if bones_filter and n not in bones_filter:
                    continue
                acc[n] = acc.get(n, 0.0) + gw * w
        W.append(acc)
    set_weights(dst, W)


def rigid_islands(ob, source, anchor_fn=None):
    """Stiff pieces (buttons, fringe cords, pads, buckles) must not squash across their own thickness: every loose
    island takes ONE weight set, sampled from `source` (a WeightSource of the cloth under it) at its anchor
    (default: island centre)."""
    n = 0
    for isl in loose_islands(ob):
        vids = set()
        for fi in isl:
            vids.update(ob.data.polygons[fi].vertices)
        cs = [ob.data.vertices[i].co for i in vids]
        c = sum(cs, Vector()) / len(cs)
        ws = source.at(anchor_fn(c, cs) if anchor_fn else c)
        for i in vids:
            for g in list(ob.data.vertices[i].groups):
                ob.vertex_groups[g.group].remove([i])
            for nm, w in ws.items():
                vg = ob.vertex_groups.get(nm) or ob.vertex_groups.new(name=nm)
                vg.add([i], w, "REPLACE")
        n += 1
    log("rigid islands", ob.name, n)


def skirt_weights(co, top_z, hem_z, cx=0.0, cy=0.0, root="pelvis", thigh_l="thigh_l", thigh_r="thigh_r",
                  left_is_plus_x=True):
    """Long coat skirts / kilts / robes: pelvis at the waist, following the thighs more toward the hem. The FRONT
    panels each belong to their own thigh (a raised knee carries its panel instead of punching through it); only
    toward the back seam do the two thighs share the cloth. Measured on ExampleGame: knees no longer pierce."""
    t = max(0.0, min(1.0, (top_z - co.z) / max(1e-4, top_z - hem_z)))
    phi = abs(math.atan2(co.x - cx, cy - co.y))          # 0 = front (-Y), pi = back seam
    share = max(0.0, min(1.0, (phi - 2.0) / (math.pi - 2.0)))
    front = max(0.0, 1.0 - phi / 1.6)
    tf = min(1.0, t / 0.25)
    follow = (1.0 - front) * 0.85 * t ** 1.1 + front * 0.97 * sstep(tf)
    on_l = (co.x > cx) == left_is_plus_x
    frac_l = 0.5 + 0.5 * (1.0 if on_l else -1.0) * (1.0 - share)
    return {root: 1.0 - follow, thigh_l: follow * frac_l, thigh_r: follow * (1.0 - frac_l)}


# ---------------------------------------------------------------------------------------------- the context
class Ctx:
    def __init__(self, body, arm, bone_map=None, classes=DEFAULT_CLASSES, mat_fn=None):
        self.body, self.arm = body, arm
        self.B = dict(bone_map or {})
        self.classes = classes
        self.layers = {}          # name -> BVHTree of the finished (pre-solidify) layer surface
        self.parts = []
        self.mat_fn = mat_fn or self._mat
        me = body.data
        gi = {g.index: g.name for g in body.vertex_groups}
        self.dom = []
        for v in me.vertices:
            best, bw = None, 0.0
            for g in v.groups:
                if g.weight > bw:
                    best, bw = gi.get(g.group), g.weight
            self.dom.append(best or "root")
        self.cls = [self.cls_of(b) for b in self.dom]
        self.refresh_body()
        self.body_w = WeightSource(body)

    # bones ------------------------------------------------------------------------------------------
    def bone(self, name):
        return self.arm.data.bones[self.B.get(name, name)]

    def head(self, name):
        return self.bone(name).head_local.copy()

    def cls_of(self, bone):
        b = bone or ""
        for pre, c in self.classes:
            if b.startswith(pre):
                return c
        return "torso"

    def landmarks(self):
        """Print the numbers every cut is built from. Re-measure for each new body."""
        L = {}
        for n in ("pelvis", "spine_03", "neck_01", "Head", "upperarm_l", "lowerarm_l", "hand_l", "thigh_l",
                  "calf_l", "foot_l"):
            try:
                L[n] = tuple(round(x, 3) for x in self.head(n))
            except KeyError:
                pass
        zs = [v.co.z for v in self.body.data.vertices]
        L["height"] = round(max(zs) - min(zs), 3)
        log("landmarks", L)
        return L

    def refresh_body(self):
        bm = bmesh.new()
        bm.from_mesh(self.body.data)
        bm.normal_update()
        self.bvh = BVHTree.FromBMesh(bm)
        bm.free()

    def _mat(self, name):
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name)
            m.use_nodes = True
        return m

    def bind(self, ob):
        ob.parent = self.arm
        md = ob.modifiers.new("Armature", "ARMATURE")
        md.object = self.arm
        self.parts.append(ob)
        return ob

    def slim(self, arm_k=0.78, chest_k=0.12, depth_k=0.18, thigh_k=0.94):
        """Superhero base bodies (Quaternius UBC) show biceps, pecs and abs through every pushed-out layer. Slim the
        BODY in rest pose before any garment (ExampleGame sc_human.py): arms toward their axis, upper chest narrower
        and flatter, thighs a little. Call before layer(); it refreshes the BVH."""
        sh = self.head("upperarm_l")
        z0 = self.head("spine_03").z - 0.19
        for v, c in zip(self.body.data.vertices, self.cls):
            if c == "arm":
                ax = Vector((v.co.x, sh.y, sh.z))
                v.co = ax + (v.co - ax) * arm_k
            elif c == "torso" and v.co.z > z0:
                f = min(1.0, (v.co.z - z0) / 0.18)
                v.co.x *= 1.0 - chest_k * f
                v.co.y = 0.02 + (v.co.y - 0.02) * (1.0 - depth_k * f)
            elif c == "thigh":
                ax = Vector((math.copysign(abs(self.head("thigh_l").x), v.co.x), self.head("thigh_l").y, v.co.z))
                v.co = ax + (v.co - ax) * thigh_k
        self.body.data.update()
        self.refresh_body()
        self.body_w = WeightSource(self.body)
        log("body slimmed")

    # garment from the body --------------------------------------------------------------------------
    def layer(self, name, cuts, offset, mat, smooth=3, thick=0.004, over=(), over_gap=0.004, shape=None,
              edge_smooth=6, post=None, lining_mat=None):
        """A garment as a copy of the body: cut along smooth implicit curves, smoothed like cloth inside its edges
        (smooth = passes; 2-4 tight hose/stock, 8-12 shirt/waistcoat, 16-18 coat/boots, which hides muscle and
        toes), pushed `offset` outside the body and `over_gap` outside every layer in `over`, thickened outward
        by `thick` (real cloth thickness: no paper edges), then skinned with the BODY's weights (it is the body's
        own copy, so weights come for free and every layer moves together)."""
        ob = self.body.copy()
        ob.data = self.body.data.copy()
        ob.name = name
        ob.modifiers.clear()
        ob.shape_key_clear() if ob.data.shape_keys else None
        bpy.context.scene.collection.objects.link(ob)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in cuts:
            bm_cut(bm, f)
        if shape:
            shape(bm)
        inner = [v for v in bm.verts if not v.is_boundary]
        for _ in range(3):
            for _ in range(smooth):
                bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True,
                                      use_axis_z=True)
            push_out(bm, self.bvh, offset)
        bm.normal_update()
        if edge_smooth:
            relax_boundary(bm, edge_smooth)
            bm.normal_update()
        for _ in range(2):
            push_out(bm, self.bvh, offset)
            for o in over:
                if o in self.layers:
                    push_out(bm, self.layers[o], over_gap, 0.045)
        if post:
            bm.normal_update()
            post(bm)
        self.layers[name] = bvh_of_bm(bm)
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.materials.clear()
        ob.data.materials.append(self.mat_fn(mat))
        if lining_mat:
            ob.data.materials.append(self.mat_fn(lining_mat))
        for p in ob.data.polygons:
            p.material_index = 0
        if thick > 0:
            solidify_apply(ob, thick, mat_offset=1 if lining_mat else 0)
        smooth_shade(ob, 50)
        log("layer", name, "verts", len(ob.data.vertices))
        return self.bind(ob)

    def sleeve_ease(self, bm, x0=0.22, z_min=None, pct=0.85, strength=0.7):
        """A sleeve is a loose cloth tube: per 1 cm slice along each arm (rest pose, arms along X) pull every vertex
        toward a smoothed 85th-percentile radius, so biceps / deltoid muscle of the base body never shows."""
        if z_min is None:
            z_min = self.head("upperarm_l").z - 0.15
        for sd in (1.0, -1.0):
            bins = {}
            for v in bm.verts:
                ax = v.co.x * sd
                if ax > x0 and v.co.z > z_min:
                    bins.setdefault(int(ax * 100), []).append(v)
            cen, rad = {}, {}
            for k, vs in bins.items():
                cy = sum(v.co.y for v in vs) / len(vs)
                cz = sum(v.co.z for v in vs) / len(vs)
                rs = sorted(math.hypot(v.co.y - cy, v.co.z - cz) for v in vs)
                cen[k], rad[k] = (cy, cz), rs[min(len(rs) - 1, int(len(rs) * pct))]
            for k, vs in bins.items():
                nb = [rad[j] for j in range(k - 2, k + 3) if j in rad]
                tgt = sum(nb) / len(nb)
                cy, cz = cen[k]
                for v in vs:
                    w = strength * min(1.0, max(0.0, (v.co.x * sd - x0) / 0.08))
                    dy, dz = v.co.y - cy, v.co.z - cz
                    r = math.hypot(dy, dz)
                    if r > 1e-5 and w > 0:
                        s = (r + (tgt - r) * w) / r
                        v.co.y, v.co.z = cy + dy * s, cz + dz * s

    def elbow_folds(self, ob, depth=0.006, width=0.055, period=0.018, back_gathers=True):
        """Rings of creases round each elbow, deepest in the crook; soft vertical gathers across the back waist.
        Both solidified shells move together along the limb's radial direction, so thickness stays even."""
        el = self.head("lowerarm_l")
        n = 0
        for v in ob.data.vertices:
            c = v.co
            ax = abs(c.x)
            d = ax - abs(el.x)
            env = math.exp(-(d / width) ** 2)
            if c.z > el.z - 0.2 and ax > 0.2 and env > 0.05:
                rad = Vector((0.0, c.y - el.y, c.z - el.z))
                if rad.length > 1e-4:
                    rad.normalize()
                    inner = 0.5 + 0.5 * max(0.0, -rad.y)
                    v.co = c + rad * (depth * env * inner * math.sin(d / period * math.pi))
                    n += 1
            elif back_gathers:
                pz = self.head("pelvis").z
                if c.y > 0.02 and pz - 0.05 < c.z < pz + 0.14 and ax < 0.17:
                    e2 = math.sin(min(1.0, max(0.0, (c.z - pz + 0.05) / 0.19)) * math.pi)
                    v.co = c + Vector((0, 1, 0)) * (0.005 * e2 * math.sin(c.x / 0.022 * math.pi))
        ob.data.update()
        log("elbow folds", ob.name, n)

    def trim_covered(self, name, cover_name, reach=0.03):
        """Delete faces of an under-layer only where ALL corners are under the cover (ray along +-normal hits it
        within reach): nothing can poke through in motion, and no hole opens beside the cover's edge."""
        tree = self.layers[cover_name]
        ob = bpy.data.objects[name]
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        under = set()
        for v in bm.verts:
            for sgn in (1.0, -1.0):
                if tree.ray_cast(v.co + v.normal * 0.001 * sgn, v.normal * sgn, reach)[0] is not None:
                    under.add(v)
                    break
        dead = [f for f in bm.faces if all(v in under for v in f.verts)]
        bmesh.ops.delete(bm, geom=dead, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()
        log("trimmed", name, "under", cover_name, len(dead))

    def rigid(self, name, bm, mat, bone):
        """Stiff props (hats, wigs, helmets, buckles, weapons): built in rest pose, bound 100% to ONE bone."""
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(self.mat_fn(mat))
        vg = ob.vertex_groups.new(name=self.B.get(bone, bone))
        vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
        smooth_shade(ob, 40)
        return self.bind(ob)

    def modelled(self, name, bm, mats, weights=None, thick=0.0, source=None, smooth_iters=8, lining=False):
        """A garment modelled on its own (sweeps, lofts, a turnaround-measured coat): weights from the body (or a
        given source such as the coat under it), then smoothed along its own edges. Use when a pushed-out copy of
        the body still shows anatomy (coats with welded sleeves, skirts, cloaks)."""
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for m in mats:
            ob.data.materials.append(self.mat_fn(m))
        if weights is not None:
            set_weights(ob, weights)
        else:
            (source or self.body_w).apply(ob)
            if smooth_iters:
                smooth_weights(ob, smooth_iters)
        if thick > 0:
            solidify_apply(ob, thick, mat_offset=1 if lining else 0)
        smooth_shade(ob, 50)
        self.layers[name] = bvh_of_obj(ob)
        return self.bind(ob)

    # body faces under the clothes -------------------------------------------------------------------
    def hide_body(self, reach=0.07, far_reach=None, keep=None, under_mat=None, under_fn=None, sink=0.005, drop=None):
        """Delete body faces wherever a garment covers them within `reach` along the skin normal (0.07 m;
        0.13 for loose skirts via far_reach={"Skirts": 0.13}). keep(face_centre) -> True keeps a face.
        under_fn(face_centre, classes) -> True keeps it but recolours it with `under_mat` and sinks it 5 mm: the
        legs under breeches + skirts stayed as a cloth-coloured under-layer, so a stride shows cloth, never skin or
        a hollow leg. drop(face_centre) -> True always deletes (feet inside shoes built on a last: the shoe IS the
        foot, so the bare foot must go even where the last is smaller than it)."""
        far_reach = far_reach or {}
        cover = [(t, far_reach.get(k, reach)) for k, t in self.layers.items()]
        bm = bmesh.new()
        bm.from_mesh(self.body.data)
        bm.normal_update()
        bm.verts.ensure_lookup_table()
        hidden = set()
        for v in bm.verts:
            o = v.co + v.normal * 0.001
            for t, r in cover:
                if t.ray_cast(o, v.normal, r)[0] is not None:
                    hidden.add(v.index)
                    break
        dead = [f for f in bm.faces if all(v.index in hidden for v in f.verts)
                or (drop is not None and drop(f.calc_center_median()))]
        if keep:
            dead = [f for f in dead if not keep(f.calc_center_median())]
        if under_fn and under_mat:
            self.body.data.materials.append(self.mat_fn(under_mat))
            ui = len(self.body.data.materials) - 1
            under = {f for f in bm.faces if under_fn(f.calc_center_median(), {self.cls[v.index] for v in f.verts})}
            for f in under:
                f.material_index = ui
            for v, d in [(v, v.normal.copy()) for v in {v for f in under for v in f.verts}]:
                v.co -= d * sink
            dead = [f for f in dead if f not in under]
            log("body faces kept as under-layer", len(under))
        bmesh.ops.delete(bm, geom=dead, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(self.body.data)
        bm.free()
        log("body faces hidden", len(dead))

    # UVs and crease shading -------------------------------------------------------------------------
    def uv_by_area(self, names, unit=0.10):
        """Smart-project, then scale so 1 UV unit = `unit` metres of real cloth: every tiling cloth map (wool,
        linen, felt) has the same thread size on every piece."""
        for n in names:
            o = bpy.data.objects.get(n)
            if o is None:
                continue
            me = o.data
            if not me.uv_layers:
                me.uv_layers.new(name="UVMap")
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode="OBJECT")
            uv = me.uv_layers[0].data
            a3 = sum(p.area for p in me.polygons)
            auv = 0.0
            for p in me.polygons:
                pts = [uv[li].uv for li in p.loop_indices]
                for t in range(1, len(pts) - 1):
                    auv += abs((pts[t] - pts[0]).cross(pts[t + 1] - pts[0])) * 0.5
            f = math.sqrt(a3 / max(auv, 1e-9)) / unit
            for d in uv:
                d.uv = d.uv * f
            log("uv", n, "scale", round(f, 2))

    def crease_ao(self, ob, samples=24, dist=0.04, strength=0.55):
        """Bake cheap crease occlusion into vertex colour R ("Col"): hemisphere rays against the garment itself and
        the body. The material multiplies base colour by it, so folds, armpits and collar roots read darker."""
        trees = [self.bvh, bvh_of_obj(ob)]
        me = ob.data
        a = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        gold = math.pi * (3 - math.sqrt(5))
        for v in me.vertices:
            n = v.normal
            t = n.orthogonal().normalized()
            b = n.cross(t)
            hit = 0
            for i in range(samples):
                z = (i + 0.5) / samples
                r = math.sqrt(1 - z * z)
                ph = i * gold
                d = (t * (r * math.cos(ph)) + b * (r * math.sin(ph)) + n * z).normalized()
                o = v.co + n * 0.0015
                if any(tr.ray_cast(o, d, dist)[0] is not None for tr in trees):
                    hit += 1
            x = 1.0 - strength * hit / samples
            a.data[v.index].color = (x, x, x, 1.0)

    # posed checks -----------------------------------------------------------------------------------
    def corrective(self, meshes, action, frame, key, centers, r0=0.12, r1=0.24, clamp=0.03):
        """Shoulder / hip correctives: rest-space offsets that make LINEAR skinning land where volume-preserving
        (dual-quaternion) skinning puts each vertex at this pose, only within r0..r1 of `centers` (world points,
        e.g. both upperarm heads). Stored as shape key `key`, exported as a UE morph target and driven from C++
        while that clip plays. This fixed the 'squished shoulder' when an arm rose for a wave."""
        sc = bpy.context.scene
        set_action(self.arm, action)
        sc.frame_set(frame)
        AW = self.arm.matrix_world
        M = {pb.name: AW @ pb.matrix @ pb.bone.matrix_local.inverted() @ AW.inverted() for pb in self.arm.pose.bones}
        dmax = 0.0
        for o in meshes:
            md = next((m for m in o.modifiers if m.type == "ARMATURE"), None)
            if md is None:
                continue
            W, Wi = o.matrix_world, o.matrix_world.inverted()
            pos = []
            for pv in (False, True):
                md.use_deform_preserve_volume = pv
                dg = bpy.context.evaluated_depsgraph_get()
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                pos.append([v.co.copy() for v in me.vertices])
                ev.to_mesh_clear()
            md.use_deform_preserve_volume = False
            gi = {g.index: g.name for g in o.vertex_groups}
            offs = {}
            for v in o.data.vertices:
                wp = W @ v.co
                mask = 1 - smoothstep(r0, r1, min((wp - c).length for c in centers))
                if mask <= 0:
                    continue
                ws = [(gi[g.group], g.weight) for g in v.groups if gi[g.group] in M and g.weight > 0]
                tot = sum(w for _, w in ws)
                if tot <= 0 or len(ws) < 2:
                    continue
                A = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
                for n, w in ws:
                    A = A + (Wi @ M[n] @ W).to_3x3() * (w / tot)
                dpos = pos[1][v.index] - pos[0][v.index]
                if dpos.length < 1e-5:
                    continue
                try:
                    d = A.inverted() @ dpos
                except ValueError:
                    continue
                if d.length > clamp:
                    d = d.normalized() * clamp
                offs[v.index] = d * mask
            if not offs or max(d.length for d in offs.values()) < 0.0004:
                continue
            if o.data.shape_keys is None:
                o.shape_key_add(name="Basis", from_mix=False)
            sk = o.shape_key_add(name=key, from_mix=False)
            sk.value = 0.0
            for i, d in offs.items():
                sk.data[i].co = o.data.vertices[i].co + d
                dmax = max(dmax, d.length)
        log("corrective", key, action.name, frame, "max mm", round(dmax * 1000, 1))
        set_action(self.arm, None)
        for pb in self.arm.pose.bones:
            pb.matrix_basis = Matrix()
        sc.frame_set(0)


def clearance(arm, action, frames, pairs, min_mm=1.0):
    """Posed check over a clip: for (piece, [others]) pairs, the closest approach in mm and how many vertices come
    within `min_mm`. A piece that touches or crosses in any frame is a bug to fix in shape, weights or clip."""
    sc = bpy.context.scene
    set_action(arm, action)
    worst = {}
    for fr in frames:
        sc.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        cache = {}
        for pn, against in pairs:
            ev = bpy.data.objects[pn].evaluated_get(dg)
            me = ev.to_mesh()
            for an in against:
                if an not in cache:
                    cache[an] = BVHTree.FromObject(bpy.data.objects[an].evaluated_get(dg), dg)
                n_close, dmin = 0, 9.0
                for v in me.vertices:
                    hit = cache[an].find_nearest(v.co, 0.02)   # rigged pieces share the armature space
                    if hit[0] is None:
                        continue
                    dmin = min(dmin, hit[3])
                    n_close += hit[3] < min_mm / 1000
                k = pn + ">" + an
                w = worst.get(k, (0, 9.0, fr))
                if n_close > w[0] or dmin < w[1]:
                    worst[k] = (max(w[0], n_close), min(w[1], dmin), fr)
            ev.to_mesh_clear()
    set_action(arm, None)
    sc.frame_set(0)
    bad = {k: (v[0], round(v[1] * 1000, 1), v[2]) for k, v in worst.items() if v[0] > 0}
    log("clearance", action.name, "touching (verts, closest mm, frame):", bad or "none")
    return bad


def poke_through(arm, action, frames, body, garments, reach=0.03):
    """Skin through cloth, per frame: a body vertex pokes when a garment surface lies UNDER it (a ray from the
    vertex inward, along -normal, hits the garment within `reach`). At rest no cloth is under the skin, so any hit
    in a pose is skin outside the cloth. Reports the worst share of covered vertices and its frame."""
    sc = bpy.context.scene
    set_action(arm, action)
    worst = (0.0, None, 0)
    for fr in frames:
        sc.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        trees = [BVHTree.FromObject(bpy.data.objects[g].evaluated_get(dg), dg) for g in garments]
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        n = tot = 0
        for v in me.vertices:
            o, d = v.co, v.normal
            covered = any(t.ray_cast(o + d * 0.0005, d, 0.08)[0] is not None for t in trees)
            inside = any(t.ray_cast(o - d * 0.0005, -d, reach)[0] is not None for t in trees)
            if covered or inside:
                tot += 1
                n += inside
        ev.to_mesh_clear()
        share = n / max(1, tot)
        if share > worst[0]:
            worst = (share, fr, n)
    set_action(arm, None)
    sc.frame_set(0)
    log("poke-through", action.name, "worst %.2f%% (%d verts) at frame %s" % (worst[0] * 100, worst[2], worst[1]))
    return worst
