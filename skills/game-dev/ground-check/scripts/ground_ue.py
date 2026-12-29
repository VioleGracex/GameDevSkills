# Runs inside Unreal (started by ground_check.py). Measures how every placed object meets the ground. Read-only unless job["apply"].
# Each object's real lowest vertices are taken (8 directions round the base) and a ray goes down from each one to what is under it.
import json, math, os, re
import unreal

JOB = json.load(open(os.environ["GROUND_CHECK_JOB"], encoding="utf-8"))
OUT = JOB["out"]
KINDS = [(k, re.compile(p, re.I)) for k, p in JOB["kinds"]]
RULES = JOB["rules"]                 # kind -> [max gap cm, least depth cm, least depth share of height, most depth share]
SKIP = re.compile(JOB["skip"], re.I)
GROUND = re.compile(JOB["ground"], re.I)
SL = unreal.SystemLibrary
CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
NODRAW = unreal.DrawDebugTrace.NONE
V = unreal.Vector
NOTES = {}


def vertices(sm):
    """all corner points of the mesh in its own space; (points, how)"""
    try:
        pts = []
        for s in range(sm.get_num_sections(0)):
            r = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, s)
            pts += [(p.x, p.y, p.z) for p in r[0]]
        if pts: return pts, "mesh"
    except Exception as e: NOTES["section reader"] = str(e)[:160]
    try:
        d = sm.get_static_mesh_description(0); n = d.get_vertex_count(); pts = []
        for i in range(n):
            p = d.get_vertex_position(unreal.VertexID(i)); pts.append((p.x, p.y, p.z))
        if pts: return pts, "mesh"
    except Exception as e: NOTES["vertex reader"] = str(e)[:160]
    b = sm.get_bounding_box(); a, c = b.min, b.max
    return [(x, y, z) for x in (a.x, c.x) for y in (a.y, c.y) for z in (a.z, c.z)], "box"


def base_of(pts):
    """lowest band, farthest point in each of 8 directions. For a table that is its legs, for a trunk its rim."""
    lo = min(p[2] for p in pts); hi = max(p[2] for p in pts); band = max(1.5, min(12.0, (hi - lo) * .04))
    low = [p for p in pts if p[2] <= lo + band]
    cx = sum(p[0] for p in low) / len(low); cy = sum(p[1] for p in low) / len(low); best = {}
    for p in low:
        r = math.hypot(p[0] - cx, p[1] - cy); k = int((math.atan2(p[1] - cy, p[0] - cx) + math.pi) / (2 * math.pi) * 8) % 8
        if k not in best or r > best[k][0]: best[k] = (r, p)
    return [p for _, p in best.values()] + [min(low, key=lambda p: p[2])], (cx, cy, lo), hi - lo   # the very lowest point too: a round rock stands on it


CACHE = {}
def local(sm):
    k = sm.get_path_name()
    if k not in CACHE:
        pts, how = vertices(sm); CACHE[k] = (pts[::max(1, len(pts) // 4000)], base_of(pts), how)
    return CACHE[k]


def world_base(sm, t):
    pts, base, how = local(sm); up = t.transform_location(V(0, 0, 1)) - t.transform_location(V(0, 0, 0))
    s = t.scale3d; w = lambda p: (lambda q: (q.x, q.y, q.z))(t.transform_location(V(*p)))
    if up.z > .985 * abs(s.z):
        b = [w(p) for p in base[0]]; c = w(base[1]); return b, c, base[2] * abs(s.z), how, 0.0
    b, c, h = base_of([w(p) for p in pts])
    return b, c, h, how, math.degrees(math.acos(max(-1, min(1, up.z / max(1e-6, math.sqrt(up.x ** 2 + up.y ** 2 + up.z ** 2))))))


def ray(world, a, b, ignore):
    h = SL.line_trace_single(world, V(*a), V(*b), CH, True, ignore, NODRAW, True)
    if not h: return None
    t = h.to_tuple()
    if not t[0]: return None
    actor = comp = None
    for x in t:
        if isinstance(x, unreal.Actor): actor = x
        elif isinstance(x, unreal.PrimitiveComponent): comp = x
    return {"p": t[5] if isinstance(t[5], unreal.Vector) else t[4], "n": t[7] if isinstance(t[7], unreal.Vector) else V(0, 0, 1), "actor": actor, "comp": comp}


def down(world, p, up, comp, ign):
    """what the base point p stands on: passes through the object itself and through things that only lean over or into it"""
    z = p[2] + up
    for _ in range(40):
        q = ray(world, (p[0], p[1], z), (p[0], p[1], p[2] - 3000), ign)
        if not q: return None
        if q["comp"] == comp or (q["p"].z > p[2] + 5 and not is_ground(q["actor"])): z = q["p"].z - .2; continue
        return q
    return None


def is_ground(actor):
    if actor is None: return True
    if isinstance(actor, unreal.LandscapeProxy) or GROUND.search(actor.get_actor_label()): return True
    o, e = actor.get_actor_bounds(False); return max(e.x, e.y) > 1500 and e.z < max(e.x, e.y) * .5


def kind_of(name, h, w):
    for k, r in KINDS:
        if r.search(name): return k
    return "flat" if h < 12 and w > h * 5 else "stand"


def check(world, actor, comp, sm, t, name, idx):
    b, c, h, how, tilt = world_base(sm, t); rad = max(math.hypot(p[0] - c[0], p[1] - c[1]) for p in b)
    kind = kind_of(name, h, rad * 2); gap_ok, bury_cm, bury_share, most = RULES[kind]
    row = {"name": name, "i": idx, "kind": kind, "x": round(c[0]), "y": round(c[1]), "z": round(c[2]), "h": round(h, 1), "r": round(rad, 1), "how": how, "tilt": round(tilt, 1)}
    ign = [actor] if idx < 0 and len(actor.get_components_by_class(unreal.MeshComponent)) == 1 else []
    gaps = []; flat = []; norm = []
    up = max(60.0, h * .9) if kind != "flat" else 40.0
    for p in b:
        q = down(world, (c[0] + (p[0] - c[0]) * .97, c[1] + (p[1] - c[1]) * .97, p[2]), up, comp, ign)   # a little inside, or the ray scrapes down the object's own side
        if q: gaps.append(p[2] - q["p"].z); flat.append(c[2] - q["p"].z); norm.append(q["n"].z)
    if not gaps: row.update(v="NO GROUND", cm=0, why="nothing under it: the ground has no collision, or it hangs in the air"); return row
    if len(gaps) < len(b): gaps.append(999.0); flat.append(999.0)
    if kind == "plant":                     # leaves hang out over stones and dips: a tuft stands where its middle stands
        k = sorted(range(len(gaps)), key=lambda i: gaps[i])[:max(1, (len(gaps) + 1) // 2)]; gaps = [gaps[i] for i in k]; flat = [flat[i] for i in k]
    hi, lo = max(gaps), min(gaps); row["gap_hi"], row["gap_lo"] = round(hi, 1), round(lo, 1)
    row["slope"] = round(math.degrees(math.acos(max(-1, min(1, min(norm))))), 1); row["on"] = ""
    need = min(max(bury_cm, bury_share * h), 60.0)
    if lo > gap_ok:
        v, cm, why = "FLOAT", lo, "whole base is %.0f cm above the ground" % lo
    elif hi > gap_ok and max(flat) > gap_ok:      # not when only the object's own rounded underside rises off the ground
        if hi > 900: v, cm, why = "EDGE", 100.0, "part of the base hangs over an edge"
        else: v, cm, why = "EDGE", hi, "one side is %.0f cm in the air, the other %s" % (hi, "%.0f cm deep" % -lo if lo < -1 else "touches")
    elif kind == "flat" and h + hi < 1.0: v, cm, why = "SWALLOWED", -(h + hi), "ground covers it"
    elif kind != "flat" and -hi > max(most * h, need + 8): v, cm, why = "SUNK", -hi, "%.0f%% of its height is under the ground" % (-hi / max(h, 1) * 100)
    elif need > 0 and -hi < need - .5: v, cm, why = "SHALLOW", need + hi, "only %.0f cm deep, wants %.0f cm: looks set down, not planted" % (max(0, -hi), need)
    else: v, cm, why = "OK", 0.0, ""
    row.update(v=v, cm=round(cm, 1), why=why)
    if v in ("EDGE", "SHALLOW", "FLOAT") and hi < 900:
        dz = -(max(0.0, hi) + need) if v != "SHALLOW" else -(need + hi); depth = -(lo + dz); row["dz"] = round(dz, 1)
        if kind != "flat" and depth > max(most * h, need + 8): row["fix"] = "level the ground here, tilt it to the slope, or add a footing: lowering alone would bury %.0f%%" % (depth / max(h, 1) * 100)
        elif kind == "flat": row["fix"] = "tilt it to the slope (%.0f deg)" % row["slope"]
        else: row["fix"] = "lower %.0f cm" % -dz
    elif v in ("SUNK", "SWALLOWED"): row["fix"] = "raise %.0f cm" % (-hi - need if v == "SUNK" else 2 - (h + hi))
    if v == "FLOAT" and idx < 0:           # a lamp on a wall or a jar's lid is held by something else
        o, e = actor.get_actor_bounds(False)
        got = SL.box_overlap_actors(world, o, V(e.x + 2, e.y + 2, e.z + 2), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, [actor])
        got = [g for g in (got or []) if not is_ground(g)]
        if got: row.update(v="HELD?", why="off the ground but touching %s: look whether that holds it" % got[0].get_actor_label()); row.pop("fix", None); row.pop("dz", None)
    # something standing inside its base (posts in stalls, rocks through poles). Plants and rocks may grow into each other
    if kind in ("pole", "stand", "tree") and rad > 4 and row["v"] != "NO GROUND":
        z = c[2] + max(8.0, min(h * .3, 80.0)); worst = 0; other = None
        ring = sorted(((p[0], p[1]) for p in b[:8]), key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0])); n = len(ring)
        for i in range(n):                 # a square prop has only corners: look through the middle of its sides too, where it really has a side
            e = ((ring[i][0] + ring[(i + 1) % n][0]) / 2, (ring[i][1] + ring[(i + 1) % n][1]) / 2); r = math.hypot(e[0] - c[0], e[1] - c[1])
            if r < 1: continue
            o = ((e[0] - c[0]) / r * 5, (e[1] - c[1]) / r * 5); q = ray(world, (e[0] + o[0], e[1] + o[1], z), (e[0] - o[0], e[1] - o[1], z), [])
            if q and q["actor"] == actor: ring.append(e)
        for p in ring:
            for s, e in (((c[0], c[1], z), (p[0], p[1], z)), ((p[0], p[1], z), (c[0], c[1], z))):
                q = ray(world, s, e, ign)
                if not q or is_ground(q["actor"]) or q["actor"] == actor: continue
                on = q["actor"].get_actor_label(); ok, oe = q["actor"].get_actor_bounds(False)
                if kind_of(on, oe.z * 2, max(oe.x, oe.y) * 2) in ("plant", "rock", "flat") or ok.z - oe.z > c[2] + 10: continue
                d = math.hypot(p[0] - c[0], p[1] - c[1]) - math.hypot(q["p"].x - c[0], q["p"].y - c[1])
                if d > max(4, worst): worst, other = d, on
        if other: row["pierced"] = other; row["pierce_cm"] = round(worst, 1)
    return row


def selftest():
    """a small unsaved level whose right answers are known: label -> verdict"""
    unreal.EditorLoadingAndSavingUtils.new_blank_map(False); B = "/Engine/BasicShapes/"
    def put(label, shape, loc, scale, pitch=0.0):
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), unreal.Rotator(roll=0, pitch=pitch, yaw=0))
        a.static_mesh_component.set_static_mesh(unreal.load_asset(B + shape)); a.set_actor_scale3d(V(*scale)); a.set_actor_label(label)
    put("Floor", "Cube", (0, 0, -50), (60, 60, 1)); put("Ground_slope", "Cube", (6000, 0, 0), (40, 40, 1), 20)
    for i, (label, shape, z, sc) in enumerate((
            ("Barrel_OK", "Cylinder", 50, (1, 1, 1)), ("Barrel_FLOAT", "Cylinder", 58, (1, 1, 1)), ("Barrel_SUNK", "Cylinder", 10, (1, 1, 1)),
            ("Pole_OK", "Cylinder", 190, (.2, .2, 4)), ("Pole_SHALLOW", "Cylinder", 200, (.2, .2, 4)), ("Palm_FLOAT", "Cylinder", 206, (.3, .3, 4)),
            ("Rug_OK", "Cube", 1, (2, 2, .02)), ("Rug_SWALLOWED", "Cube", -3, (2, 2, .02)), ("Rock_OK", "Sphere", 35, (1, 1, 1)), ("Rock_SHALLOW", "Sphere", 50, (1, 1, 1)))):
        put(label, shape, (-2000 + i * 400, 0, z), sc)
    put("Barrel_EDGE_cliff", "Cylinder", (0, 3000, 50), (1, 1, 1)); put("Barrel_EDGE_slope", "Cylinder", (6000, 0, 103.2), (1, 1, 1))
    put("Barrel_NOGROUND", "Cylinder", (0, 9000, 50), (1, 1, 1))
    put("Wall_OK", "Cube", (0, 1500, 150), (4, .2, 3)); put("Lantern_HELD", "Cube", (0, 1525, 200), (.3, .3, .3))
    try:                                       # scattered plants are instances of one component
        ft = unreal.new_object(unreal.FoliageType_InstancedStaticMesh); ft.set_editor_property("mesh", unreal.load_asset(B + "Cone"))
        unreal.InstancedFoliageActor.add_instances(unreal.EditorLevelLibrary.get_editor_world(), ft, [unreal.Transform(V(-1000, -1500, z), unreal.Rotator(0, 0, 0), V(1, 1, 1)) for z in (50, 70)])
    except Exception as e: NOTES["instances not tested"] = str(e)[:200]
    put("Crate_PIERCED", "Cube", (1500, 1500, 50), (1, 1, 1)); put("Box_through", "Cube", (1530, 1500, 60), (.2, .2, 1.2))


def run_map(mp):
    selftest() if mp == "SELFTEST" else unreal.EditorLoadingAndSavingUtils.load_map(mp); world = unreal.EditorLevelLibrary.get_editor_world()
    rows = []; skipped = {}; total = 0; moved = 0; capped = 0
    # Unreal prepares meshes in the background: until one is ready, rays go straight through it. Reading its points waits for it.
    for m in {c.static_mesh for a in unreal.EditorLevelLibrary.get_all_level_actors() for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh}: local(m)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lab = a.get_actor_label()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.static_mesh
            if not sm or not c.is_visible(): continue
            nm = "%s (%s)" % (lab, sm.get_name())
            inst = isinstance(c, unreal.InstancedStaticMeshComponent)
            if SKIP.search(nm) or (not inst and is_ground(a)): skipped[sm.get_name()] = skipped.get(sm.get_name(), 0) + 1; continue
            if inst:
                n = c.get_instance_count(); total += n; step = max(1, int(math.ceil(n / JOB["max_instances"]))); capped += n - len(range(0, n, step))
                for i in range(0, n, step):
                    t = c.get_instance_transform(i, True); rows.append(check(world, a, c, sm, t if not isinstance(t, tuple) else t[-1], nm, i))
            else:
                total += 1; r = check(world, a, c, sm, c.get_world_transform(), nm, -1); rows.append(r)
                if JOB["apply"] and r.get("fix", "").startswith("lower") and c == a.root_component:
                    a.add_actor_world_offset(V(0, 0, r["dz"]), False, False); moved += 1; r["applied"] = True
    if moved: unreal.EditorLoadingAndSavingUtils.save_current_level()
    name = mp.rsplit("/", 1)[-1]
    json.dump({"map": mp, "total": total, "checked": len(rows), "not_checked": capped, "moved": moved, "skipped": skipped, "notes": NOTES, "rows": rows},
              open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"))
    unreal.log_warning("GROUNDCHECK MAP %s checked %d" % (name, len(rows)))


if JOB["mode"] == "check":
    for m in JOB["maps"]: run_map(m)
    unreal.log_warning("GROUNDCHECK DONE")
else:                                   # pictures of the worst ones, camera low and close, looking along the ground
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    plan = []
    for m, shots in JOB["shots"].items():
        plan.append(("load", m)); plan += [("shot", s) for s in shots]
    st = {"i": 0, "wait": 5, "cam": None, "busy": False}

    def tick(dt):
        if st["busy"]: return
        st["busy"] = True
        try:
            if st["wait"] > 0: st["wait"] -= 1; return
            if st["i"] >= len(plan): unreal.log_warning("GROUNDCHECK DONE"); unreal.unregister_slate_post_tick_callback(H); unreal.EditorPythonScripting.set_keep_python_script_alive(False); SL.quit_editor(); return
            k, x = plan[st["i"]]; st["i"] += 1
            if k == "load":
                les.load_level(x); st["cam"] = eas.spawn_actor_from_class(unreal.CameraActor, V(0, 0, 500)); st["wait"] = 400
                st["cam"].camera_component.set_editor_property("constrain_aspect_ratio", False)
            else:
                world = unreal.EditorLevelLibrary.get_editor_world(); d = min(900.0, max(140.0, x["r"] * 3.2, min(x["h"], 400) * 1.1)); tgt = (x["x"], x["y"], x["z"] + min(x["h"] * .25, 60)); best = None
                for a in range(0, 360, 45):          # the clearest side
                    p = (tgt[0] + d * math.cos(math.radians(a)), tgt[1] + d * math.sin(math.radians(a)), tgt[2] + d * .22)
                    g = ray(world, (p[0], p[1], p[2] + 300), (p[0], p[1], p[2] - 600), [])
                    if g and g["p"].z + 25 > p[2]: p = (p[0], p[1], g["p"].z + 25)
                    q = ray(world, p, tgt, []); free = 1e9 if not q else math.dist((q["p"].x, q["p"].y, q["p"].z), p)
                    if best is None or free > best[0]: best = (free, p)
                p = best[1]; dx, dy, dz = (tgt[i] - p[i] for i in range(3))
                st["cam"].set_actor_location_and_rotation(V(*p), unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), yaw=math.degrees(math.atan2(dy, dx))), False, False)
                st["cam"].camera_component.set_editor_property("field_of_view", 50)
                unreal.AutomationLibrary.take_high_res_screenshot(960, 540, x["file"], st["cam"]); st["wait"] = 45
        finally: st["busy"] = False
    unreal.EditorPythonScripting.set_keep_python_script_alive(True)      # or the editor closes as soon as this file ends
    H = unreal.register_slate_post_tick_callback(tick)
