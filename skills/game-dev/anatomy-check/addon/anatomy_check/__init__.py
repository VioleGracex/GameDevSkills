bl_info = {"name": "Anatomy Check", "author": "VioleGracex", "version": (1, 0, 2), "blender": (4, 2, 0), "location": "3D View > Sidebar (N) > Anatomy",
           "description": "One button runs every anatomy check: range of motion, clip limits, twist, rings, colour sheets, clipping and hand grip", "category": "Animation"}
import bpy, json, os, re, subprocess, sys, tempfile, time, webbrowser
from bpy.props import BoolProperty, CollectionProperty, EnumProperty, IntProperty, PointerProperty, StringProperty
HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = [("range", "Range of motion"), ("clips", "Clips in joint limits"), ("twist", "Arm and wrist twist"), ("rings", "Rings (squash)"), ("flicker", "Flicker and cloth clipping"), ("color", "Colour sheets and clipping"), ("hands", "Hand grip")]
ICON = {"PASS": "CHECKMARK", "FAIL": "CANCEL", "LOOK": "HIDE_OFF", "NOT CHECKED": "QUESTION", "NOT NEEDED": "REMOVE", "": "TIME"}
JOB = {}                                       # the running check: proc, log, out, start

def tool():
    """(python, anatomy_check.py): written by install_addon.py, or the copy next to this add-on."""
    try: py, script = open(os.path.join(HERE, "tool_path.txt"), encoding="utf-8").read().splitlines()[:2]
    except (OSError, ValueError): py, script = "python", os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts", "anatomy_check.py")
    return py, script
def rig_of(c):
    o = c.object
    if o and o.type == "ARMATURE": return o
    if o and o.type == "MESH":
        a = next((m.object for m in o.modifiers if m.type == "ARMATURE" and m.object), None)
        if a: return a
    A = [a for a in c.scene.objects if a.type == "ARMATURE"]
    return max(A, key=lambda a: sum(len(m.data.vertices) for m in c.scene.objects if m.type == "MESH" and any(x.type == "ARMATURE" and x.object == a for x in m.modifiers)), default=None)
def redraw():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == "VIEW_3D": a.tag_redraw()

class AC_Check(bpy.types.PropertyGroup):
    key: StringProperty(); label: StringProperty(); state: StringProperty(); note: StringProperty()
class AC_Fault(bpy.types.PropertyGroup):
    text: StringProperty(); clip: StringProperty(); frame: IntProperty(); has_frame: BoolProperty(); check: StringProperty(); look: BoolProperty()
def go_there(s, c):
    if 0 <= s.index < len(s.faults): show(c, s.faults[s.index])
class AC_Settings(bpy.types.PropertyGroup):
    body: EnumProperty(name="Body", items=[("auto", "Find it", "Human, unless the game says otherwise"), ("human", "Human", "Whole human body"), ("arms", "First-person arms", "Only arms and hands"), ("other", "Animal or machine", "Needs a joint list")], default="auto")
    joints: StringProperty(name="Joint list", subtype="FILE_PATH", description="JSON with the joints of an animal or machine")
    prop: PointerProperty(name="Held item", type=bpy.types.Object, poll=lambda s, o: o.type == "MESH", description="Leave empty: items hanging on a hand bone are found by themselves")
    side: EnumProperty(name="Hand", items=[("auto", "Find it", ""), ("r", "Right", ""), ("l", "Left", ""), ("b", "Both", "")], default="auto")
    grip: EnumProperty(name="Grip", items=[("hold", "Hold", "The hand carries or wraps the item"), ("pinch", "Pinch", "Thumb and finger squeeze it")], default="hold")
    only_active: BoolProperty(name="Only the clip on screen", description="Much faster than every clip in the file")
    show: BoolProperty(name="Choose checks", description="Tick the ones you want, or run one with its play button"); full: BoolProperty(name="Full (slow)", description="Colour sheets of every clip and 9 grip moments per clip. Use it before a review or release")
    status: StringProperty(); result: StringProperty(); report: StringProperty()
    checks: CollectionProperty(type=AC_Check); faults: CollectionProperty(type=AC_Fault); index: IntProperty(update=go_there)
for k, label in CHECKS: AC_Settings.__annotations__["use_" + k] = BoolProperty(name=label, default=True)

def show(c, f):
    """Put the clip and frame of a fault on screen and select the bone it names."""
    a = rig_of(c); act = bpy.data.actions.get(f.clip)
    if not a: return
    if act:
        ad = a.animation_data_create(); ad.action = act
        if getattr(act, "slots", None) and not ad.action_slot: ad.action_slot = act.slots[0]
    if f.has_frame: c.scene.frame_set(f.frame)
    names = [b for b in a.data.bones.keys() if re.search(r"(?<![\w.])" + re.escape(b) + r"(?![\w.])", f.text)]
    if names:
        a.data.bones.active = a.data.bones[names[0]]
        for p in a.pose.bones:
            for holder in (p, p.bone):          # Blender 5 keeps the selection on the pose bone, older ones on the bone
                try: holder.select = p.name in names
                except AttributeError: pass

class AC_OT_run(bpy.types.Operator):
    bl_idname = "anatomy_check.run"; bl_label = "Check everything"; bl_description = "Runs the ticked anatomy checks on a copy of this file. You can keep working"
    only: StringProperty(options={"SKIP_SAVE", "HIDDEN"})
    @classmethod
    def poll(cls, c): return not JOB
    def execute(self, c):
        s = c.scene.anatomy_check; a = rig_of(c); py, script = tool()
        if not a: self.report({"ERROR"}, "No armature in this file"); return {"CANCELLED"}
        if not os.path.isfile(script): self.report({"ERROR"}, "Checker not found. Run install_addon.py again"); return {"CANCELLED"}
        want = [self.only] if self.only else [k for k, _ in CHECKS if getattr(s, "use_" + k)]
        if not want: self.report({"ERROR"}, "Every check is switched off"); return {"CANCELLED"}
        if s.body == "other" and "range" in want and not s.joints: self.report({"WARNING"}, "No joint list: range of motion will say NOT CHECKED")
        name = os.path.splitext(os.path.basename(bpy.data.filepath))[0] or "untitled"
        out = os.path.join(tempfile.gettempdir(), "anatomy_check", re.sub(r"[^A-Za-z0-9_-]+", "_", name) + time.strftime("_%H%M%S")); os.makedirs(out, exist_ok=True); f = os.path.join(out, name + ".blend")
        bpy.ops.wm.save_as_mainfile(filepath=f, copy=True)          # a copy: the open file is never touched
        cmd = [py, "-u", script, f, "--out", os.path.join(out, "check"), "--body", s.body, "--armature", a.name, "--grip", s.grip, "--only", ",".join(want)]
        if s.joints: cmd += ["--joints", bpy.path.abspath(s.joints)]
        if s.prop: cmd += ["--prop", s.prop.name]
        if s.side != "auto": cmd += ["--side", s.side]
        if s.full: cmd += ["--full"]
        if s.only_active:
            act = a.animation_data and a.animation_data.action
            if not act: self.report({"ERROR"}, "No clip on screen"); return {"CANCELLED"}
            cmd += ["--actions", act.name]
        log = open(os.path.join(out, "run.txt"), "w", encoding="utf-8"); env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}; env.update(BLENDER_EXE=bpy.app.binary_path, PYTHONIOENCODING="utf-8")
        try: p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, creationflags=0x08000000 if os.name == "nt" else 0)
        except OSError as e: self.report({"ERROR"}, "Could not start: %s" % e); return {"CANCELLED"}
        JOB.update(p=p, log=log, out=out, t=time.time(), scene=c.scene.name); s.checks.clear(); s.faults.clear(); s.result = s.report = ""; s.status = "Starting"
        for k, label in CHECKS:
            if k in want: x = s.checks.add(); x.key, x.label = k, label
        bpy.app.timers.register(poll, first_interval=1.0); return {"FINISHED"}
def poll():
    if not JOB: return None
    sc = bpy.data.scenes.get(JOB["scene"])
    if sc is None: JOB.clear(); return None    # another file was opened: the report is still written to disk
    s = sc.anatomy_check; t = open(os.path.join(JOB["out"], "run.txt"), encoding="utf-8", errors="replace").read(); S = os.path.join(JOB["out"], "check", "summary.json")
    for m in re.finditer(r"^  (.{38}) (PASS|FAIL|LOOK|NOT CHECKED|NOT NEEDED)", t, re.M):
        i = ["Range", "Clips", "Arm", "Rings", "Surfaces", "Colour", "Hand"].index(m[1].split()[0]); k = CHECKS[i][0]
        for x in s.checks:
            if x.key == k: x.state = m[2]
    done = sum(bool(x.state) for x in s.checks); s.status = "%d of %d checks, %d s" % (done, len(s.checks), time.time() - JOB["t"]) if "clips, items" in t else "Waiting for the queue, %d s" % (time.time() - JOB["t"])
    redraw()
    if JOB["p"].poll() is None: return 1.0
    JOB["log"].close(); JOB.clear()
    if not os.path.isfile(S):
        L = [l for l in t.splitlines() if l.strip()]; s.result = "NOT CHECKED"; s.status = (L[-1] if L else "The check did not start")[:200]; return None
    j = json.load(open(S, encoding="utf-8")); s.result, s.report, s.status = j["result"], j["report"], "%d to fix, %d s%s" % (len(j["faults"]), j["seconds"], "" if len(j["checks"]) == len(CHECKS) else " (partial check)")
    for x in s.checks:
        r = j["checks"].get(x.key, {}); x.state, x.note = r.get("state", "NOT CHECKED"), r.get("note", "")
    for f in j["faults"]:
        x = s.faults.add(); x.text, x.clip, x.check, x.look = f["text"], f.get("clip") or "", f["check"], bool(f.get("look")); x.has_frame = f.get("frame") is not None; x.frame = int(f.get("frame") or 0)
    redraw(); return None
class AC_OT_stop(bpy.types.Operator):
    bl_idname = "anatomy_check.stop"; bl_label = "Stop"; bl_description = "Stop the running check"
    def execute(self, c):
        if JOB:
            p = JOB["p"]
            if os.name == "nt": subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=0x08000000)
            else: p.terminate()
            JOB["log"].close(); JOB.clear(); c.scene.anatomy_check.status = "Stopped"; c.scene.anatomy_check.result = "NOT CHECKED"
        return {"FINISHED"}
class AC_OT_report(bpy.types.Operator):
    bl_idname = "anatomy_check.report"; bl_label = "Open the report"; bl_description = "All pictures and the fix list, in the browser"
    @classmethod
    def poll(cls, c): return os.path.isfile(c.scene.anatomy_check.report)
    def execute(self, c): webbrowser.open("file:///" + c.scene.anatomy_check.report.replace("\\", "/")); return {"FINISHED"}
class AC_UL_faults(bpy.types.UIList):
    bl_idname = "AC_UL_faults"
    def draw_item(self, c, layout, data, x, icon, active, prop, index=0, flt=0):
        r = layout.row(align=True); r.label(text=x.text, icon="HIDE_OFF" if x.look else "CANCEL")
        q = r.row(); q.alignment = "RIGHT"; q.label(text=("%s  %d" % (x.clip, x.frame)) if x.has_frame else (x.clip or "model"))
class AC_PT_panel(bpy.types.Panel):
    bl_idname = "AC_PT_panel"; bl_label = "Anatomy Check"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Anatomy"
    def draw(self, c):
        L = self.layout; s = c.scene.anatomy_check; a = rig_of(c); L.label(text=a.name if a else "No armature in this file", icon="ARMATURE_DATA")
        k = L.column(); k.enabled = not JOB; k.prop(s, "body")
        if s.body == "other": k.prop(s, "joints")
        k.prop(s, "prop"); r = k.row(align=True); r.prop(s, "side"); r.prop(s, "grip"); k.prop(s, "only_active"); k.prop(s, "show", icon="TRIA_DOWN" if s.show else "TRIA_RIGHT", emboss=False)
        if s.show:
            for key, _ in CHECKS:
                q = k.row(align=True); q.prop(s, "use_" + key); q.operator("anatomy_check.run", text="", icon="PLAY").only = key
            k.prop(s, "full")
        r = L.row(); r.scale_y = 1.6
        if JOB: r.operator("anatomy_check.stop", icon="PAUSE")
        else: n = sum(getattr(s, "use_" + key) for key, _ in CHECKS); r.operator("anatomy_check.run", text="Check everything" if n == len(CHECKS) else "Run %d check%s" % (n, "" if n == 1 else "s"), icon="VIEWZOOM")
        if s.status: L.label(text=((s.result + ": ") if s.result else "") + s.status, icon=ICON.get(s.result, "TIME"))
        if s.checks:
            b = L.box().column(align=True)
            for x in s.checks:
                r = b.row(); r.label(text=x.label, icon=ICON.get(x.state, "TIME")); q = r.row(); q.alignment = "RIGHT"; q.label(text=x.state.capitalize() or "Waiting")
                if x.state == "NOT CHECKED" and x.note: b.label(text="    " + x.note)
        if s.faults:
            L.label(text="Click a line to see it"); L.template_list("AC_UL_faults", "", s, "faults", s, "index", rows=6)
            if 0 <= s.index < len(s.faults):
                col = L.column(align=True); w = max(24, int(c.region.width / 8)); line = ""
                for word in s.faults[s.index].text.split():
                    if len(line) + len(word) > w: col.label(text=line); line = ""
                    line += word + " "
                col.label(text=line)
        if s.report: L.operator("anatomy_check.report", icon="URL")
CLS = (AC_Check, AC_Fault, AC_Settings, AC_OT_run, AC_OT_stop, AC_OT_report, AC_UL_faults, AC_PT_panel)
def register():
    for k in CLS: bpy.utils.register_class(k)
    bpy.types.Scene.anatomy_check = PointerProperty(type=AC_Settings)
def unregister():
    if bpy.app.timers.is_registered(poll): bpy.app.timers.unregister(poll)
    del bpy.types.Scene.anatomy_check
    for k in reversed(CLS): bpy.utils.unregister_class(k)
if __name__ == "__main__": register()
