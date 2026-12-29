"""Twist check: fails any clip whose arm bones roll past human limits (the "candy-wrapper elbow").

Why: SkimmingForTheSpring H-32 (5 Dec) - palms-up keyed as 85 deg of roll on the lowerarm alone, on a rig with no
twist bones: the elbow skin wrung into a spiral. JOINT_LIMITS.md already said lowerarm twist <= 20; nothing checked it.

Run (through the gate) on exported FBX clips or a .blend with actions:
  python _tools/heavy_lock.py --game <Game> -- <blender.exe> -b -P _tools/twist_check.py -- [--rest <rig>] <file.fbx|file.blend> [...]
Prints one line per violation and exits 1 if any (TWIST-FAIL), 0 if clean (TWIST-OK), 2 if a clip cannot be judged or nothing was measured.

--rest <skinned .fbx | rig .blend>: the character's bind pose. NEEDED for animation-only FBX clips (no mesh): Blender's
FBX importer has no bind pose for them and builds the rest skeleton from the clip's first frame, so matrix_basis twist
is measured from a posed arm and mixes swing into twist (SkimmingForTheSpring A_Naiad_Bless, 5 Dec: read -71/76 deg,
true twist 40; its BlessHold read ~0, true 40). With --rest, each bone's rotation relative to its parent is compared
with the same relation in the reference rest skeleton (bones matched by name), then split into swing and twist.
An animation-only FBX without --rest is reported TWIST-UNKNOWN (exit 2), never as a pass.

Twist = rotation about the bone's own Y axis (swing-twist split of the pose-space rotation vs rest), per frame.
With twist bones beside the hand (UE layout), the hand is measured against the twist bone nearest the wrist (13 Dec).
Limits (degrees, = JOINT_LIMITS.md): upperarm 60, lowerarm 20 (45 on a rig with *twist* bones, split across them), hand/wrist 35,
any *twist* bone 60, and no twist jump > 30 between frames on any arm bone. Roll needed beyond these must come from
the shoulder (upper arm) or be spread over twist bones - never piled on one forearm bone.
"""
import bpy, sys, math, re, os

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REST = None
if "--rest" in args:
    i = args.index("--rest")
    REST = os.path.abspath(args[i + 1])
    args = args[:i] + args[i + 2:]
# relative paths broke once read_factory_settings ran (a .blend --rest resolved to C:\<rel>, the run died with no verdict)
args = [os.path.abspath(a) for a in args]


def load(path):
    """import an FBX or append a .blend's objects/actions; returns the new objects"""
    before = set(bpy.data.objects)
    if path.lower().endswith(".blend"):
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = list(src.objects)
            dst.actions = list(src.actions)
        for o in dst.objects:
            if o is not None:
                bpy.context.scene.collection.objects.link(o)
    else:
        bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def wrist_ref(data_bones, name):
    """UE-style forearms keep the twist bones beside the hand (both children of lowerarm): the hand's own wrist twist is then
    measured against the twist bone nearest the wrist, not against lowerarm, whose roll the twist bones already spread
    (HeckleTheOracle, 13 Dec: hand 57 deg vs lowerarm, of which twist_02 carried 45 = 12 at the wrist). None = use the parent."""
    b = data_bones[name]
    if not b.parent or not re.search(r"(^|_)hand(_|$)", name.lower()):
        return None
    tw = [c for c in b.parent.children if "twist" in c.name.lower()]
    if not tw:
        return None
    return max(tw, key=lambda c: (c.head_local - b.parent.head_local).length).name


def rest_rel(rig):
    """bone name -> its rest rotation relative to its parent (or its wrist twist bone, see wrist_ref), world-oriented 3x3"""
    W = rig.matrix_world.to_3x3().normalized()
    out = {}
    for b in rig.data.bones:
        if b.parent:
            p = rig.data.bones[wrist_ref(rig.data.bones, b.name) or b.parent.name]
            out[b.name] = (W @ p.matrix_local.to_3x3().normalized()).inverted() @ (W @ b.matrix_local.to_3x3().normalized())
    return out

def twist_deg(q):
    # swing-twist about local Y
    w, y = q.w, q.y
    n = math.hypot(w, y)
    if n < 1e-8:
        return 180.0
    a = 2.0 * math.degrees(math.atan2(y / n, w / n))
    return (a + 180.0) % 360.0 - 180.0

def limit_for(name, has_twist_bones):
    n = name.lower()
    if "twist" in n:
        return 60.0
    if re.search(r"(lower_?arm|forearm|lowerarm)", n):
        return 45.0 if has_twist_bones else 20.0
    if re.search(r"(upper_?arm|upperarm)", n):
        return 60.0   # JOINT_LIMITS.md
    if re.search(r"(^|_)hand(_|$)|wrist", n) and "ik" not in n:
        return 35.0   # JOINT_LIMITS.md
    return None

bad = 0
unknown = 0
measured = 0
for path in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ref = None
    if REST:
        ref_objs = load(REST)
        ref = next((o for o in ref_objs if o.type == "ARMATURE"), None)
        ref_rel = rest_rel(ref) if ref else None
        ref_acts = set(bpy.data.actions)
    if path.lower().endswith(".blend") and not REST:
        bpy.ops.wm.open_mainfile(filepath=path)
        new = list(bpy.data.objects)
    else:
        new = load(path)
    has_mesh = any(o.type == "MESH" for o in new) or path.lower().endswith(".blend")
    use_ref = REST is not None and ref is not None
    if not has_mesh and not use_ref:
        print(f"TWIST-UNKNOWN {path}: animation-only FBX, no bind pose (Blender takes frame 1 as rest);"
              " pass --rest <skinned .fbx or rig .blend>")
        unknown += 1
        continue
    for rig in [o for o in new if o.type == "ARMATURE"]:
        names = [b.name for b in rig.data.bones]
        has_tw = any("twist" in b.lower() and ("arm" in b.lower()) for b in names)
        lim = {b: limit_for(b, has_tw) for b in names}
        lim = {b: v for b, v in lim.items() if v is not None}
        skin = {b: v for b, v in lim.items() if rig.data.bones[b].use_deform}      # control and helper bones move no skin
        lim = skin or lim
        acts = [a for a in bpy.data.actions if not (REST and a in ref_acts)] or [None]
        for act in acts:
            if act is None:
                continue
            rig.animation_data_create()
            rig.animation_data.action = act
            if getattr(act, 'slots', None) and not rig.animation_data.action_slot:      # Blender 4.4+: without its slot an action plays nothing
                rig.animation_data.action_slot = act.slots[0]
            f0, f1 = (int(x) for x in act.frame_range)
            prev = {}
            worst = {}
            for f in range(f0, f1 + 1):
                bpy.context.scene.frame_set(f)
                for b, L in lim.items():
                    pb = rig.pose.bones[b]
                    if use_ref and b in ref_rel and pb.parent:
                        W = rig.matrix_world.to_3x3().normalized()
                        pp = rig.pose.bones[wrist_ref(rig.data.bones, b) or pb.parent.name]
                        cur = (W @ pp.matrix.to_3x3().normalized()).inverted() @ (W @ pb.matrix.to_3x3().normalized())
                        q = (ref_rel[b].inverted() @ cur).to_quaternion()
                    else:
                        q = pb.matrix_basis.to_quaternion()
                    t = twist_deg(q)
                    if abs(t) > abs(worst.get(b, (0, 0))[0]):
                        worst[b] = (t, f)
                    if b in prev and abs(((t - prev[b]) + 180) % 360 - 180) > 30.0:
                        print(f"TWIST-FAIL {path} {act.name} f{f} {b} jump {t - prev[b]:.1f}deg > 30")
                        bad += 1
                    prev[b] = t
            measured += len(worst)
            for b, (t, f) in worst.items():
                L = lim[b]
                status = "FAIL" if abs(t) > L else "ok"
                print(f"  {act.name:28s} {b:24s} max twist {t:7.1f} at f{f}  limit {L:.0f}  {status}")
                if abs(t) > L:
                    print(f"TWIST-FAIL {path} {act.name} f{f} {b} twist {t:.1f}deg > {L:.0f}"
                          + ("" if has_tw else " (rig has no arm twist bones: take the roll at the shoulder)"))
                    bad += 1

if not bad and not unknown and not measured:      # an empty check is never a pass
    print("TWIST-UNKNOWN nothing measured: no clip, or no arm bones with known names"); sys.exit(2)
print("TWIST-FAIL total %d" % bad if bad else ("TWIST-UNKNOWN %d file(s)" % unknown if unknown else "TWIST-OK"))
sys.exit(1 if bad else (2 if unknown else 0))
