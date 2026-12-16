"""
INSIDE THE OBJECT  -  Episode 001: How does a gaming controller work?
Blender Python scene builder.  Tested on Blender 5.3 (bpy module); written to
work on Blender 4.2 LTS and newer.

HOW TO RUN (Blender GUI):
  1. Open Blender  ->  top tabs: "Scripting".
  2. Text editor: Open -> pick this file  ->  press "Run Script" (play icon).
  3. Press Numpad 0 to look through the camera, Space to play.
HOW TO RUN (command line, also renders):
  blender -b -P ito_001_controller.py -- --render --out //renders/frame_
Options after "--":
  --render            render the animation after building
  --out PATH          output prefix (default //renders/ito001_)
  --res W H           render resolution (default 360 640 = pixel look, upscale x3)
  --engine EEVEE|CYCLES
  --step N            render every Nth frame (preview)
  --save PATH.blend   save the .blend file

Model is a GENERIC controller, not any brand's product.
"""
import bpy, math, sys, json, os
from mathutils import Vector

# ---------------------------------------------------------------- args
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, n=1, default=None):
    if name in argv:
        i = argv.index(name)
        v = argv[i + 1:i + 1 + n]
        return v if n > 1 else (v[0] if n == 1 else True)
    return default
DO_RENDER = "--render" in argv
OUT = arg("--out", 1, "//renders/ito001_")
RES = [int(x) for x in arg("--res", 2, ["360", "640"])]
ENGINE = arg("--engine", 1, "EEVEE").upper()
STEP = int(arg("--step", 1, "1"))
SAVE = arg("--save", 1, None)
LABELS_JSON = arg("--labels", 1, None)

FPS = 24
END = 672  # 28 s

# ---------------------------------------------------------------- palette (retro)
PAL = {
    "shell_top":  (0.86, 0.84, 0.80),
    "shell_bot":  (0.22, 0.20, 0.32),
    "pcb":        (0.05, 0.42, 0.22),
    "trace":      (0.95, 0.72, 0.15),
    "chip":       (0.06, 0.06, 0.08),
    "metal":      (0.70, 0.72, 0.76),
    "rubber":     (0.10, 0.10, 0.12),
    "btn_a":      (0.15, 0.75, 0.30),
    "btn_b":      (0.90, 0.18, 0.20),
    "btn_x":      (0.15, 0.45, 0.95),
    "btn_y":      (0.98, 0.80, 0.10),
    "copper":     (0.85, 0.45, 0.20),
    "battery":    (0.15, 0.55, 0.90),
    "signal":     (0.10, 1.00, 0.95),
    "weight":     (0.95, 0.35, 0.65),
}

# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, END
scn.render.fps = FPS

def mat(name, col, emit=0.0, rough=0.45, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

M = {k: mat(k, v) for k, v in PAL.items()}
M["signal"] = mat("signal_glow", PAL["signal"], emit=12.0)
M["trace"] = mat("trace", PAL["trace"], rough=0.3, metal=0.6)
M["metal"] = mat("metal", PAL["metal"], rough=0.25, metal=1.0)

def set_parent(o, parent):
    bpy.context.view_layer.update()
    o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()

def finish(o, m, bevel=0.0, segs=2, parent=None):
    o.data.materials.append(M[m] if isinstance(m, str) else m)
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width, b.segments = bevel, segs
        b.limit_method = "ANGLE"
    for p in o.data.polygons:
        p.use_smooth = False  # faceted low-poly look
    if parent:
        set_parent(o, parent)
    return o

def box(name, loc, size, m, bevel=0.08, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel, parent=parent)

def cyl(name, loc, r, d, m, verts=12, bevel=0.05, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return finish(o, m, bevel, parent=parent)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    scn.collection.objects.link(o)
    o.location = loc
    if parent: set_parent(o, parent)
    return o

def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale; o.keyframe_insert("scale", frame=f)

def grip(name, s, z, d, m, bevel, parent):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=2.0, depth=d, location=(s * 5.2, -2.0, z))
    o = bpy.context.object; o.name = name
    o.scale = (1, 1.55, 1); o.rotation_euler = (0, 0, math.radians(s * 20))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return finish(o, m, bevel, parent=parent)

# ================================================================= MODEL
ROOT = empty("CONTROLLER_ROOT")

# --- bottom shell + grips
shell_b = empty("BottomShell", parent=ROOT)
box("Shell_Bottom_Body", (0, 0.4, -0.9), (11.0, 6.4, 1.6), "shell_bot", 0.35, parent=shell_b)
for s in (-1, 1):
    g = grip(f"Grip_{'L' if s<0 else 'R'}", s, -0.95, 1.5, "shell_bot", 0.2, shell_b)

# --- top shell (faceplate)
shell_t = empty("TopShell", parent=ROOT)
box("Shell_Top_Plate", (0, 0.4, 0.55), (11.0, 6.4, 0.5), "shell_top", 0.2, parent=shell_t)
for s in (-1, 1):
    g = grip(f"TopGrip_{'L' if s<0 else 'R'}", s, 0.53, 0.46, "shell_top", 0.1, shell_t)

# --- face buttons (ABXY) with rubber dome + contact pads on PCB
BTN_POS = {"A": (4.2, 0.2), "B": (5.1, 1.1), "X": (3.3, 1.1), "Y": (4.2, 2.0)}
buttons = {}
for n, (x, y) in BTN_POS.items():
    e = empty(f"Btn_{n}", (x, y, 1.05), parent=ROOT)
    cyl(f"Btn_{n}_Cap", (x, y, 1.05), 0.38, 0.45, f"btn_{n.lower()}", 12, 0.08, parent=e)
    buttons[n] = e
    dome = cyl(f"Dome_{n}", (x, y, 0.28), 0.42, 0.3, "rubber", 12, 0.1, parent=ROOT)
    dome.name = f"RubberDome_{n}"
    cyl(f"Pad_{n}", (x, y, 0.1), 0.3, 0.04, "trace", 12, 0, parent=ROOT)

# --- D-pad
dpad = empty("DPad", (-4.2, 1.1, 1.0), parent=ROOT)
box("DPad_H", (-4.2, 1.1, 1.0), (1.8, 0.6, 0.35), "rubber", 0.06, parent=dpad)
box("DPad_V", (-4.2, 1.1, 1.0), (0.6, 1.8, 0.35), "rubber", 0.06, parent=dpad)

# --- PCB
pcb = empty("PCB_Group", parent=ROOT)
box("PCB_Board", (0, 0.6, 0.0), (10.0, 5.2, 0.16), "pcb", 0.03, parent=pcb)
chip = box("MCU_Chip", (0, 1.0, 0.2), (1.3, 1.3, 0.22), "chip", 0.03, parent=pcb)
for i in range(6):  # chip legs
    for s in (-1, 1):
        box(f"Pin_{i}_{s}", (-0.5 + i * 0.2, 1.0 + s * 0.72, 0.12), (0.06, 0.18, 0.04), "metal", 0, parent=chip)
usb = box("USB_Port", (0, 3.05, 0.25), (1.0, 0.5, 0.35), "metal", 0.05, parent=pcb)
ant = box("Antenna", (-1.8, 2.8, 0.1), (1.4, 0.25, 0.04), "trace", 0, parent=pcb)
# traces (button A -> chip -> USB / antenna)
TRACE_PTS = [(4.2, 0.2), (2.6, 0.2), (2.6, 1.0), (0.65, 1.0)]
OUT_PTS = [(0, 1.65), (0, 2.8)]
ANT_PTS = [(-0.65, 1.3), (-1.8, 1.3), (-1.8, 2.7)]
def trace_line(pts, name):
    for i in range(len(pts) - 1):
        a, b = Vector((*pts[i], 0.09)), Vector((*pts[i + 1], 0.09))
        mid, d = (a + b) / 2, (b - a)
        sx, sy = (abs(d.x) + 0.08, 0.08) if abs(d.x) > abs(d.y) else (0.08, abs(d.y) + 0.08)
        box(f"{name}_{i}", mid, (sx, sy, 0.02), "trace", 0, parent=pcb)
trace_line(TRACE_PTS, "TraceA"); trace_line(OUT_PTS, "TraceUSB"); trace_line(ANT_PTS, "TraceAnt")

# --- analogue sticks: gimbal + shaft + cap + 2 potentiometers (X and Y)
sticks = {}
for side, x in (("L", -2.2), ("R", 2.2)):
    y = -1.2
    base = box(f"Stick{side}_Gimbal", (x, y, 0.35), (1.3, 1.3, 0.55), "rubber", 0.08, parent=pcb)
    piv = empty(f"Stick{side}_Pivot", (x, y, 0.45), parent=ROOT)
    cyl(f"Stick{side}_Shaft", (x, y, 0.9), 0.14, 1.0, "metal", 8, 0, parent=piv)
    cap = cyl(f"Stick{side}_Cap", (x, y, 1.45), 0.62, 0.3, "rubber", 14, 0.1, parent=piv)
    potx = box(f"Stick{side}_PotX", (x + 0.95, y, 0.35), (0.45, 0.7, 0.5), "btn_x", 0.04, parent=pcb)
    poty = box(f"Stick{side}_PotY", (x, y - 0.95, 0.35), (0.7, 0.45, 0.5), "btn_b", 0.04, parent=pcb)
    wx = cyl(f"Stick{side}_WiperX", (x + 1.2, y, 0.35), 0.12, 0.08, "metal", 8, 0, rot=(0, math.radians(90), 0), parent=pcb)
    wy = cyl(f"Stick{side}_WiperY", (x, y - 1.2, 0.35), 0.12, 0.08, "metal", 8, 0, rot=(math.radians(90), 0, 0), parent=pcb)
    sticks[side] = dict(piv=piv, wx=wx, wy=wy)

# --- vibration (ERM) motors with off-centre weights, in the grips
motors = {}
for side, s in (("L", -1), ("R", 1)):
    grp = empty(f"Motor{side}", (s * 5.2, -2.4, -0.8), parent=ROOT)
    cyl(f"Motor{side}_Can", (s * 5.2, -2.4, -0.8), 0.45, 1.2, "metal", 12, 0.04, rot=(0, math.radians(90), 0), parent=grp)
    rot = empty(f"Motor{side}_Rotor", (s * 5.2 + s * 0.8, -2.4, -0.8), parent=grp)
    w = cyl(f"Motor{side}_Weight", (s * 5.2 + s * 0.8, -2.4, -0.5), 0.42 if side == "L" else 0.32, 0.3, "weight", 10, 0.03,
            rot=(0, math.radians(90), 0), parent=rot)
    motors[side] = dict(grp=grp, rot=rot)
    # spin with a driver (linear, runs during motor scene)
    d = rot.driver_add("rotation_euler", 0).driver
    d.type = "SCRIPTED"
    d.expression = f"(max(0, min(frame, 520) - 400) * {1.2 if side=='L' else 1.6})"

# --- battery
batt = box("Battery", (0, -0.6, -0.75), (3.0, 1.4, 0.8), "battery", 0.1, parent=ROOT)

# --- signal pulse + wireless rings
pulse = cyl("SignalPulse", (4.2, 0.2, 0.15), 0.16, 0.12, "signal", 10, 0, parent=ROOT)
pulse.scale = (0, 0, 0)
rings = []
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.04, location=(-1.8, 2.8, 0.2))
    r = bpy.context.object; r.name = f"WirelessRing_{i}"; finish(r, "signal", parent=ROOT)
    r.scale = (0, 0, 0); rings.append(r)

# ================================================================= ANIMATION
def hold(o, f0, f1, **kw):
    key(o, f0, **kw); key(o, f1, **kw)

# 1) Hero + button A press (0-72): small idle bob of controller
key(ROOT, 1, rot=(0, 0, -25)); key(ROOT, 72, rot=(0, 0, 0)); key(ROOT, 600, rot=(0, 0, 0)); key(ROOT, 672, rot=(0, 0, 20))
for o in [buttons["A"]]:
    b0 = o.location.copy()
    key(o, 40, loc=b0); key(o, 44, loc=b0 - Vector((0, 0, 0.3))); key(o, 50, loc=b0)

# 2) Faceplate separation (72-150): top shell + buttons + dpad lift away; bottom shell drops
upper = [shell_t, dpad] + list(buttons.values())
for o in upper:
    p = o.location.copy()
    key(o, 72, loc=p); key(o, 110, loc=p + Vector((0, 0, 3.0))); key(o, 150, loc=p + Vector((0, 0, 45))); key(o, 576, loc=p + Vector((0, 0, 45)))
    key(o, 630, loc=p)
for o in [sticks["L"]["piv"], sticks["R"]["piv"]]:  # stick caps stay with board
    pass
p = shell_b.location.copy()
key(shell_b, 110, loc=p); key(shell_b, 150, loc=p + Vector((0, 0, -1.8))); key(shell_b, 576, loc=p + Vector((0, 0, -1.8))); key(shell_b, 630, loc=p)

# 3) Exploded internals (150-240): battery drops, motors slide out, chip pops
def explode(o, off, t0=150, t1=200, back0=576, back1=630):
    p = o.location.copy()
    key(o, t0, loc=p); key(o, t1, loc=p + Vector(off)); key(o, back0, loc=p + Vector(off)); key(o, back1, loc=p)
explode(batt, (0, 0, -2.4))
explode(motors["L"]["grp"], (-2.6, -0.6, 1.0))
explode(motors["R"]["grp"], (2.6, -0.6, 1.0))
explode(chip, (0, 0, 0.9), 230, 255, 290, 312)

# 5) Stick tilt (312-408): pivot rotation; wipers follow
L = sticks["L"]
for f, rx, ry in [(320, 0, 0), (336, 0, 22), (352, 0, -22), (368, -22, 0), (384, 22, 0), (400, 0, 0)]:
    key(L["piv"], f, rot=(rx, ry, 0))
    key(L["wx"], f, rot=(ry * 4, 90, 0))
    key(L["wy"], f, rot=(90, rx * 4, 0))

# 7) Signal path (504-576): A pressed again, pulse travels along trace, rings expand
a0 = BTN_POS["A"]
path = [(*a0, 0.15), (2.6, 0.2, 0.15), (2.6, 1.0, 0.15), (0.0, 1.0, 0.55), (-1.8, 1.3, 0.15), (-1.8, 2.75, 0.15)]
f = 512
key(pulse, f - 1, loc=path[0], scale=(0, 0, 0)); key(pulse, f, loc=path[0], scale=(1, 1, 1))
for pt in path[1:]:
    f += 8; key(pulse, f, loc=pt, scale=(1, 1, 1))
key(pulse, f + 2, loc=path[-1], scale=(0, 0, 0))
RING_START = f
for i, r in enumerate(rings):
    s = RING_START + i * 6
    key(r, s, scale=(0, 0, 0)); key(r, s + 1, scale=(0.3, 0.3, 0.3)); key(r, s + 18, scale=(3.5, 3.5, 3.5)); key(r, s + 19, scale=(0, 0, 0))

# ================================================================= CAMERA + LIGHTS
cam_target = empty("CamTarget", (0, 0, 0))
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 32; cam_d.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("Camera", cam_d); scn.collection.objects.link(cam); scn.camera = cam
tt = cam.constraints.new("TRACK_TO"); tt.target = cam_target; tt.track_axis = "TRACK_NEGATIVE_Z"; tt.up_axis = "UP_Y"

SHOTS = [  # frame, camera location, target location
    (1,   (7, -29, 17),  (0, 0, 0)),       # hero wide
    (40,  (4, -24, 14),  (0.8, 0, 0)),
    (72,  (0, -28, 20),  (0, 0, 1.5)),     # pull back for lift
    (150, (2, -25, 22),  (0, 0.3, 0)),     # internals revealed
    (220, (-11, -22, 15), (0, 0, -0.5)),   # orbit exploded view
    (240, (-4, -12, 10), (0, 1, 0.5)),     # push-in chip
    (300, (-2, -8, 7),   (0, 1, 1)),
    (312, (-6, -10, 10), (-2.2, -1.4, 0.6)),  # left stick macro
    (400, (-9, -8, 9),   (-2.2, -1.4, 0.6)),
    (412, (15, -11, 6),  (8.2, -3.0, 0.2)),   # right motor macro
    (500, (16, -6, 5),   (8.2, -3.0, 0.2)),
    (510, (0.8, -7, 24), (1.0, 1.4, 0)),     # top-down signal path
    (576, (0.0, -6, 24), (0.6, 1.4, 0)),
    (630, (6, -29, 17),  (0, 0, 0)),       # reassemble wide
    (672, (0, -25, 13),  (0, 0, 0)),       # final hero
]
for f, cl, tl in SHOTS:
    key(cam, f, loc=cl); key(cam_target, f, loc=tl)

def light(name, kind, loc, energy, col, size=4):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); scn.collection.objects.link(o); o.location = loc
    c = o.constraints.new("TRACK_TO"); c.target = ROOT; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o
light("Key", "AREA", (-10, -12, 18), 3000, (1.0, 0.95, 0.88), 8)
light("Fill", "AREA", (12, -14, 8), 900, (0.75, 0.82, 1.0), 10)
light("Rim_Cyan", "AREA", (-10, 14, 6), 2200, (0.2, 0.95, 1.0), 6)
light("Rim_Magenta", "AREA", (12, 12, 4), 2200, (1.0, 0.25, 0.75), 6)

# retro background (deep purple)
w = bpy.data.worlds.new("RetroWorld"); scn.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.035, 0.02, 0.07, 1); bg.inputs[1].default_value = 1.0

# ================================================================= RENDER SETTINGS
r = scn.render
r.resolution_x, r.resolution_y, r.resolution_percentage = RES[0], RES[1], 100
r.filter_size = 0.5  # crisper pixels
if ENGINE == "CYCLES":
    r.engine = "CYCLES"; scn.cycles.samples = 16; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
else:
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: r.engine = e; break
        except TypeError: pass
scn.view_settings.view_transform = "Standard"
scn.view_settings.look = "None"
r.image_settings.file_format = "PNG"
r.filepath = OUT
scn.frame_step = STEP

# ================================================================= LABEL ANCHORS (for 2D overlay)
from bpy_extras.object_utils import world_to_camera_view
ANCHORS = {
    "BUTTON A": ("Btn_A_Cap", 1, 72),
    "FACEPLATE": ("Shell_Top_Plate", 76, 140),
    "CIRCUIT BOARD": ("PCB_Board", 160, 236),
    "MAIN CHIP (MCU)": ("MCU_Chip", 250, 306),
    "ANALOGUE STICK": ("StickL_Cap", 316, 404),
    "X POTENTIOMETER": ("StickL_PotX", 330, 404),
    "Y POTENTIOMETER": ("StickL_PotY", 330, 404),
    "RUMBLE MOTOR": ("MotorR_Can", 416, 500),
    "OFF-CENTRE WEIGHT": ("MotorR_Weight", 430, 500),
    "RUBBER DOME": ("RubberDome_A", 512, 540),
    "USB / BLUETOOTH": ("Antenna", 548, 576),
}
def export_labels(path):
    data = {}
    for f in range(1, END + 1):
        scn.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for label, (obj, a, b) in ANCHORS.items():
            if not (a <= f <= b): continue
            o = bpy.data.objects[obj].evaluated_get(dg)
            co = world_to_camera_view(scn, scn.camera.evaluated_get(dg), o.matrix_world.translation)
            data.setdefault(str(f), []).append([label, round(co.x, 4), round(1 - co.y, 4)])
    with open(path, "w") as fh: json.dump(data, fh)
if LABELS_JSON:
    export_labels(LABELS_JSON)

scn.frame_set(1)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
if DO_RENDER:
    bpy.ops.render.render(animation=True)
print("ITO001 scene built.")
