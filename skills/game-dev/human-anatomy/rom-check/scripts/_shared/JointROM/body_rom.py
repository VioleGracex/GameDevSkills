"""Per-axis body range of motion (no isotropic cones). Numbers: joint_rom.json -> "body" (sourced there).

A swing is split into a sagittal part (+ = the joint's first named direction: flex / dorsi / elev) and a lateral part
(+ = abd / rad / lat ...), each scaled from the swing angle by the direction it moved in. The allowed region is an
ellipse per quadrant (the limit of each axis is its semi-axis), so a pure movement is judged exactly against its own
clinical number and a mixed one against the blend. Twist is signed (+ = the first named rotation).
Plain sequences in, so Blender (mathutils) and plain Python both use it."""
import json, math, os

_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "joint_rom.json"), encoding="utf-8"))
BODY = _D["body"]

# joint -> (sag +, sag -, lat +, lat -, twist +, twist -) key names in the json
AXES = {
    "cervical": ("flex", "ext", "lat", "lat", "rot", "rot"),
    "thoracolumbar": ("flex", "ext", "lat", "lat", "rot", "rot"),
    "clavicle": ("elev", "dep", "prot", "retr", None, None),
    "shoulder": ("flex", "ext", "abd", "add", "rot_ext", "rot_int"),
    "elbow": ("flex", "ext", "lat", "lat", "twist", "twist"),
    "wrist": ("flex", "ext", "rad", "uln", "roll", "roll"),
    "hip": ("flex", "ext", "abd", "add", "rot_ext", "rot_int"),
    "knee": ("flex", "ext", "lat", "lat", "twist", "twist"),
    "ankle": ("dorsi", "plantar", "abd", "add", "inv", "ev"),
}


def lim(joint, kind="limit"):
    return BODY[joint][kind]


def _d(a, b): return sum(x * y for x, y in zip(a, b))
def _n(a):
    L = math.sqrt(_d(a, a)); return [x / L for x in a] if L > 1e-9 else [0.0, 0.0, 0.0]


def split_swing(neutral, now, sag_dir, lat_dir):
    """(sagittal deg, lateral deg, total swing deg) of direction `now` away from `neutral`; all vectors in one frame."""
    n, w = _n(neutral), _n(now)
    c = max(-1.0, min(1.0, _d(n, w))); s = math.degrees(math.acos(c))
    p = [w[i] - n[i] * c for i in range(3)]
    if _d(p, p) < 1e-12:
        return 0.0, 0.0, s
    p = _n(p)
    a = _n([sag_dir[i] - n[i] * _d(sag_dir, n) for i in range(3)])
    b = _n([lat_dir[i] - n[i] * _d(lat_dir, n) for i in range(3)])
    return s * _d(p, a), s * _d(p, b), s


def excess(joint, sag, lat, twist=None, kind="limit"):
    """list of (axis name, measured deg, limit deg) that are out of range; [] = inside. Ellipse per quadrant."""
    L, ax, out = BODY[joint][kind], AXES[joint], []
    ls = L[ax[0]] if sag >= 0 else L[ax[1]]
    ll = L[ax[2]] if lat >= 0 else L[ax[3]]
    e = math.hypot(sag / max(ls, 1e-6), lat / max(ll, 1e-6))
    if e > 1.0 + 1e-6:
        # name the axis that carries most of the overshoot
        if abs(sag) / max(ls, 1e-6) >= abs(lat) / max(ll, 1e-6):
            out.append((ax[0] if sag >= 0 else ax[1], abs(sag), ls))
        else:
            out.append((ax[2] if lat >= 0 else ax[3], abs(lat), ll))
        out[-1] = out[-1] + (e,)
    if twist is not None and ax[4]:
        lt = L.get(ax[4] if twist >= 0 else ax[5])
        if lt is not None and abs(twist) > lt + 1e-6:
            out.append((ax[4] if twist >= 0 else ax[5], abs(twist), lt, abs(twist) / lt))
    return out


# ------------------------------------------------------------------ couplings (joint_rom.json -> "couplings", gate:true)
COUP = _D.get("couplings", {})
SEG = _D.get("segments", {})


def _p(name): return COUP[name]["params"]


def _r(rule, text):
    import re as _re
    n = [float(x) for x in _re.findall(r"[-\d.]+", text)]
    return rule, text, (n[0] / max(n[-1], 1e-6)) if len(n) >= 2 else 1.0


def coupled(st):
    """st: one side's state {"hip": (sag, lat, twist), "knee": (flex, twist), "ankle": (sag, lat, twist), "shoulder": (sag, lat, twist)}
    (any may be missing). Returns (fails, excused): fails = [(rule, text)], excused = {(joint, axis)} whose plain limit is
    replaced by a coupled one checked here."""
    fails, exc = [], set()
    hip, knee, ank, sh = st.get("hip"), st.get("knee"), st.get("ankle"), st.get("shoulder")
    kf = knee[0] if knee else None
    if knee and knee[1] is not None:
        p = _p("knee_twist_vs_flexion"); cap = p["at0"] + (p["at90"] - p["at0"]) * min(max(kf, 0), 90) / 90
        exc.add(("knee", "twist"))
        if abs(knee[1]) > cap + 1: fails.append(_r("knee_twist_vs_flexion", "knee twisted %.0f degrees at %.0f bend, limit %.0f (the knee locks when straight)" % (abs(knee[1]), kf, cap)))
    if hip:
        hs, hl, ht = hip
        if kf is not None:
            p = _p("hip_flexion_vs_knee")
            if kf < p["knee_straight_below"] and hs > p["hip_flex_max"] + 1: fails.append(_r("hip_flexion_vs_knee", "hip flexed %.0f with the knee straight (%.0f), limit %d: hamstrings" % (hs, kf, p["hip_flex_max"])))
            p = _p("hip_extension_vs_knee")
            if kf > p["knee_bent_above"] and -hs > p["hip_ext_max"] + 1: fails.append(_r("hip_extension_vs_knee", "hip extended %.0f with the knee bent %.0f, limit %d: front thigh muscle" % (-hs, kf, p["hip_ext_max"])))
        p = _p("hip_abduction_vs_flexion")
        if hs > p["flex_above"]:
            exc.add(("hip", "abd"))
            if hl > p["abd_max"] + 1: fails.append(_r("hip_abduction_vs_flexion", "hip spread %.0f in flexion, limit %d" % (hl, p["abd_max"])))
        p = _p("hip_rotation_vs_flexion")
        if hs > p["flex_above"] and ht is not None:
            exc.update({("hip", "rot_int"), ("hip", "rot_ext")})
            lt = p["rot_ext"] if ht >= 0 else p["rot_int"]
            if abs(ht) > lt + 1: fails.append(_r("hip_rotation_vs_flexion", "hip %s rotation %.0f with the hip bent, limit %d" % ("external" if ht >= 0 else "internal", abs(ht), lt)))
    if ank and kf is not None:
        p = _p("ankle_dorsi_vs_knee")
        if kf < p["knee_straight_below"] and ank[0] > p["dorsi_max"] + 1: fails.append(_r("ankle_dorsi_vs_knee", "ankle dorsiflexed %.0f with the knee straight, limit %d: calf muscle" % (ank[0], p["dorsi_max"])))
    if sh:
        ss, sl, stw = sh
        p = _p("shoulder_horizontal_adduction")
        if ss > p["flex_above"]:
            exc.add(("shoulder", "add"))
            if -sl > p["add_max"] + 1: fails.append(_r("shoulder_horizontal_adduction", "arm %.0f across the chest, limit %d" % (-sl, p["add_max"])))
        p = _p("shoulder_abduction_vs_rotation")
        if sl > p["abd_above"] and stw is not None and stw < p["min_ext_rot"]: fails.append(_r("shoulder_abduction_vs_rotation", "arm raised sideways %.0f while turned in %.0f: the shoulder jams (needs external rotation)" % (sl, -stw)))
    el, cl = st.get("elbow"), st.get("clavicle")
    if sh:
        p = _p("hand_behind_back")
        if -sh[0] > p["ext_above"] and sh[2] is not None and sh[2] > p["max_ext_rot"] + 1:
            fails.append(_r("hand_behind_back", "arm reaches back %.0f but is turned out %.0f, limit %d: turn it in" % (-sh[0], sh[2], p["max_ext_rot"])))
        p = _p("reach_protraction")
        if el and cl and sh[0] >= p["flex_above"] and math.hypot(el[0], el[1]) < p["elbow_straight_below"] and cl[1] < p["min_prot"] - 1:
            fails.append(_r("reach_protraction", "long reach (arm %.0f, elbow straight) but the collarbone comes forward only %.0f, needs %d" % (sh[0], cl[1], p["min_prot"])))
    return fails, exc


def segment_cap(bone_name):
    """(segment key, max deg) for a single bone by name, or None."""
    n = bone_name.lower()
    for k in ("toe", "eye", "jaw", "neck_bone", "spine_bone"):
        s = SEG.get(k)
        if s and any(m in n for m in s["match"]) and not (k == "spine_bone" and "neck" in n): return k, s["max_deg"]
    return None
