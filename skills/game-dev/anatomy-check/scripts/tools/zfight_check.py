"""Find surfaces that compete for depth (z-fighting) or clip across frames in exported models.

Two faces z-fight when they face the SAME way, overlap when seen along their normal, and sit closer together than the
depth buffer can separate from the game camera (about 2 cm at 25 m on a 24-bit buffer; less precision further away).

Run (Blender, no UI):
  blender -b --factory-startup -P D:/UnrealProjects/_tools/zfight/zfight_check.py -- <file-or-folder> [...]
      [--min-gap-cm 2.0] [--unit-cm 100] [--height-cm <in-game height>] [--min-area-cm2 80]
      [--coplanar-area-cm2 4] [--coplanar-gap-cm 0.1]
      [--check-clips] [--frame-step 4] [--actions Idle,Walk,Run] [--json <report.json>]

  file-or-folder: .fbx .glb .gltf .obj .blend (folders are walked recursively).
  --unit-cm     centimetres per Blender unit in the game (FBX in metres -> 100). Ignored when --height-cm is given.
  --height-cm   the height the game scales the model to (e.g. Prop(..., 230.f)); gaps are then measured in game cm.
  --coplanar-area-cm2 / --coplanar-gap-cm  faces smaller than --min-area-cm2 are still reported when they sit flush
                (gap under coplanar-gap) against a face of ANOTHER loose part: frame corners built from separate boxes.
                Cure: one model (union the parts) or stop each piece short of the face it meets.
  --check-clips also step through animation actions (or --actions list; --frame-step 0 checks start/mid/end) to catch cloth/belt/armour overlap in motion.
Exit code 1 when any file has a finding. Every finding names both faces' materials, the gap and a world point.

Use inside a build script, before export:
  sys.path.insert(0, "D:/UnrealProjects/_tools/zfight"); import zfight_check
  bad = zfight_check.check_objects(objs, unit_cm=100.0, min_gap_cm=2.0); assert not bad, bad[:5]
"""
import sys, os, json
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PARALLEL = 0.985        # cos of the angle between same-facing normals (~10 degrees)


def _world_bmesh(objs):
    bm = bmesh.new()
    mats = []
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objs:
        if ob.type != 'MESH':
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(mats)
        mats.extend([(ob.name + ":" + (s.material.name if s.material else "none")) for s in ob.material_slots] or [ob.name + ":none"])
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(ob.matrix_world)
        for f in tmp.faces:
            f.material_index = base + min(f.material_index, max(0, len(ob.material_slots) - 1))
        me2 = bpy.data.meshes.new("_zf")
        tmp.to_mesh(me2)
        bm.from_mesh(me2)
        bpy.data.meshes.remove(me2)
        tmp.free()
        ev.to_mesh_clear()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    return bm, mats


def _sample_points(f, c):
    """Sample center + mid-inset points so partial/edge overlaps against larger faces are not missed."""
    pts = [c]
    for v in f.verts[:6]:
        pts.append(c.lerp(v.co, 0.55))
    return pts


def _two_hop_faces(bm):
    """For each face index, return the set of face indices within 2 vertex-sharing hops (same smooth crease/bevel)."""
    adj1 = []
    for f in bm.faces:
        s = {g.index for v in f.verts for g in v.link_faces}
        adj1.append(s)
    adj2 = []
    for fi, s in enumerate(adj1):
        u = set(s)
        for gj in s:
            u |= adj1[gj]
        adj2.append(u)
    return adj2


def _islands(bm):
    """Loose-part id per face (faces joined through shared vertices). Separate boxes of one frame = separate islands."""
    parent = list(range(len(bm.verts)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in bm.edges:
        a, b = find(e.verts[0].index), find(e.verts[1].index)
        if a != b:
            parent[a] = b
    return [find(f.verts[0].index) for f in bm.faces]


def check_objects(objs, unit_cm=100.0, min_gap_cm=2.0, height_cm=None, max_report=40, min_area_cm2=80.0, log_scale=True, _cached_skip=None,
                  coplanar_area_cm2=4.0, coplanar_gap_cm=0.1):
    """Return a list of findings (dicts). Empty list = clean.

    Faces under min_area_cm2 are still checked against faces of a DIFFERENT loose part when the two are (almost) exactly
    coplanar (gap < coplanar_gap_cm) and at least coplanar_area_cm2: that is the corner of a frame built from separate boxes
    whose end faces sit flush with a neighbour's face (ProbationaryHuman counter frame, 7 Dec: 36 cm2 corners flickered from
    the play camera and passed the old 80 cm2 cut). Such pairs are reported with kind "coplanar-parts".
    Cure: build the frame as ONE model (union / boolean the parts, or model it from one mesh), or stop each piece short of
    the face it meets (posts run full height, rails stop at the posts' inner faces), never two flush faces from two parts."""
    bm, mats = _world_bmesh(objs)
    if not bm.faces:
        bm.free()
        return []
    zs = [v.co.z for v in bm.verts]
    zmin = min(zs)
    if height_cm:
        unit_cm = height_cm / max(1e-6, max(zs) - min(zs))
    if log_scale:
        print("ZFIGHT-SCALE height %.3f units, %.2f cm per unit" % (max(zs) - min(zs), unit_cm))
    tol = min_gap_cm / unit_cm
    bvh = BVHTree.FromBMesh(bm)
    area_scale = unit_cm * unit_cm
    areas = [f.calc_area() * area_scale for f in bm.faces]
    if _cached_skip is not None and _cached_skip.get("nfaces") == len(bm.faces):
        skip_near = _cached_skip["adj"]
    else:
        skip_near = _two_hop_faces(bm)
        if _cached_skip is not None:
            _cached_skip["nfaces"] = len(bm.faces)
            _cached_skip["adj"] = skip_near
    island = _islands(bm)
    cop_tol = coplanar_gap_cm / unit_cm
    found, seen = [], set()
    for fi, f in enumerate(bm.faces):
        area_f = areas[fi]
        small = area_f < min_area_cm2
        if small and area_f < coplanar_area_cm2:
            continue                             # micro bevels and tiny chamfers: flicker there is not seen
        if f.normal.z < -0.9 and f.calc_center_median().z < zmin + tol:
            continue                             # underside resting on the ground: never seen
        n = f.normal
        c = f.calc_center_median()
        near = skip_near[fi]
        mat_a = mats[f.material_index] if f.material_index < len(mats) else "?"
        for p in _sample_points(f, c):
            for loc, gn, gi, dist in bvh.find_nearest_range(p, tol):
                pair = (fi, gi) if fi < gi else (gi, fi)
                if gi == fi or pair in seen or gi in near:
                    continue                     # neighbours / 2-hop bevel or crease on same continuous surface
                g = bm.faces[gi]
                if n.dot(g.normal) < PARALLEL:
                    continue                     # back to back or angled: not a depth fight
                off = p - loc
                along = abs(off.dot(n))
                lateral = (off - n * off.dot(n)).length
                if lateral > max(tol * 0.15, 1e-4):
                    continue                     # sample does not project onto the other face
                kind = "near"
                if small or areas[gi] < min_area_cm2:
                    if along > cop_tol or island[fi] == island[gi] or min(area_f, areas[gi]) < coplanar_area_cm2:
                        continue                 # small face: only flush faces of two separate parts count
                    kind = "coplanar-parts"

                seen.add(pair)
                found.append({
                    "gap_cm": round(along * unit_cm, 2),
                    "a": mat_a,
                    "b": mats[g.material_index] if g.material_index < len(mats) else "?",
                    "at": [round(x, 3) for x in p],
                    "area_cm2": round(max(area_f, areas[gi]), 1),
                    "kind": kind,
                })
    bm.free()
    found.sort(key=lambda d: (d["kind"] != "coplanar-parts", -d["area_cm2"], d["gap_cm"]))
    return found[:max_report] if max_report else found


def check_clips(objs, unit_cm=100.0, min_gap_cm=2.0, height_cm=None, max_report=40, min_area_cm2=80.0, frame_step=4, action_names=None):
    """Step through every Action (or matching `action_names`) on armatures controlling `objs`."""
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE' and any(
        (m.type == 'ARMATURE' and m.object == o) or ob.parent == o for ob in objs for m in ([m for m in ob.modifiers] if ob.type == 'MESH' else [])
    )]
    if not arms:
        arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    actions = [a for a in bpy.data.actions if a.frame_range[1] >= a.frame_range[0]]
    if action_names:
        wanted = {n.strip().lower() for n in action_names if n.strip()}
        actions = [a for a in actions if a.name.lower() in wanted]
    if not arms or not actions:
        return []

    scene = bpy.context.scene
    all_findings = []
    cached_skip = {}
    # Measure rest-pose unit_cm once when --height-cm is given so crouching/lying frames keep identical world scale
    if height_cm:
        bm0, _ = _world_bmesh(objs)
        zs = [v.co.z for v in bm0.verts] if bm0.faces else [0.0, 1.0]
        bm0.free()
        unit_cm = height_cm / max(1e-6, max(zs) - min(zs))
        height_cm = None

    for arm in arms:
        ad = arm.animation_data or arm.animation_data_create()
        orig_action = ad.action
        orig_frame = scene.frame_current
        for act in actions:
            ad.action = act
            if hasattr(ad, "action_slot") and getattr(act, "slots", None):
                for sl in act.slots:
                    if sl.target_id_type == 'OBJECT':
                        ad.action_slot = sl
                        break
            f0 = int(round(act.frame_range[0]))
            f1 = int(round(act.frame_range[1]))
            frames = sorted({f0, f1, (f0 + f1) // 2, *range(f0, f1 + 1, max(1, frame_step))}) if frame_step > 0 else sorted({f0, f1, (f0 + f1) // 2})
            for fr in frames:
                scene.frame_set(fr)
                res = check_objects(objs, unit_cm=unit_cm, min_gap_cm=min_gap_cm, height_cm=height_cm,
                                    max_report=max_report, min_area_cm2=min_area_cm2, log_scale=False, _cached_skip=cached_skip)
                for d in res:
                    d["action"] = act.name
                    d["frame"] = fr
                    all_findings.append(d)
        ad.action = orig_action
        scene.frame_set(orig_frame)
    all_findings.sort(key=lambda d: (-d["area_cm2"], d["gap_cm"]))
    return all_findings[:max_report] if max_report else all_findings


def _load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
    # UE collision hulls (UCX_/UBX_/USP_/UCP_) are never drawn: they cannot depth-fight (false findings on every hulled kit piece, Deadstep 18 Dec)
    return [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.upper().startswith(('UCX_', 'UBX_', 'USP_', 'UCP_'))]


def main(argv):
    opts = {
        "--min-gap-cm": 2.0, "--unit-cm": 100.0, "--height-cm": None,
        "--json": None, "--min-area-cm2": 80.0, "--frame-step": 4, "--actions": None,
        "--coplanar-area-cm2": 4.0, "--coplanar-gap-cm": 0.1,
    }
    flags = {"--check-clips": False}
    paths, i = [], 0
    while i < len(argv):
        if argv[i] in flags:
            flags[argv[i]] = True; i += 1
        elif argv[i] in opts:
            opts[argv[i]] = argv[i + 1]; i += 2
        else:
            paths.append(argv[i]); i += 1
    files = []
    for p in paths:
        if os.path.isdir(p):
            for r, _, fs in os.walk(p):
                files += [os.path.join(r, x) for x in fs if os.path.splitext(x)[1].lower() in (".fbx", ".glb", ".gltf", ".obj", ".blend")]
        else:
            files.append(p)
    report, bad = {}, 0
    for fp in sorted(files):
        objs = _load(fp)
        unit_cm = float(opts["--unit-cm"])
        gap_cm = float(opts["--min-gap-cm"])
        height_cm = float(opts["--height-cm"]) if opts["--height-cm"] else None
        area_cm2 = float(opts["--min-area-cm2"])
        res = check_objects(objs, unit_cm, gap_cm, height_cm, 400, area_cm2,
                            coplanar_area_cm2=float(opts["--coplanar-area-cm2"]), coplanar_gap_cm=float(opts["--coplanar-gap-cm"]))
        if flags["--check-clips"]:
            act_list = opts["--actions"].split(",") if opts["--actions"] else None
            res.extend(check_clips(objs, unit_cm, gap_cm, height_cm, 400, area_cm2, int(opts["--frame-step"]), act_list))
        report[fp] = res
        if res:
            bad += 1
            print("ZFIGHT %s: %d face pairs closer than %s cm" % (fp, len(res), opts["--min-gap-cm"]))
            seen = set()
            for d in res:
                key = (d["a"], d["b"], round(d["gap_cm"], 1), d.get("action", ""), tuple(round(c, 1) for c in d["at"]))
                if key in seen or len(seen) >= 12:
                    continue
                seen.add(key)
                extra = f"  [{d['action']} f{d['frame']}]" if "action" in d else ""
                tag = "  FLUSH-PARTS (union them / stop short)" if d.get("kind") == "coplanar-parts" else ""
                print("   gap %5.2f cm  area %7.1f cm2  %s  vs  %s  at %s%s%s" % (d["gap_cm"], d["area_cm2"], d["a"], d["b"], d["at"], extra, tag))
        else:
            print("ZFIGHT-OK %s" % fp)
    if opts["--json"]:
        with open(opts["--json"], "w") as fh:
            json.dump(report, fh, indent=1)
    print("ZFIGHT SUMMARY %d of %d files with findings" % (bad, len(files)))
    return 1 if bad else 0


if __name__ == "__main__" and "--" in sys.argv:
    sys.exit(main(sys.argv[sys.argv.index("--") + 1:]))
