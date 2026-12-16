"""
INSIDE THE OBJECT  -  Episode 001: How does a gaming controller work?  (v002 - 90 s deep-dive)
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
END = 2160  # 90 s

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

# --- face buttons (ABXY): cap -> translucent rubber dome -> carbon pill -> copper comb pads
M["dome"] = mat("dome_translucent", (0.95, 0.45, 0.55), rough=0.6)
_b = M["dome"].node_tree.nodes.get("Principled BSDF"); _b.inputs["Alpha"].default_value = 0.3
for _attr, _val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
    try: setattr(M["dome"], _attr, _val)
    except Exception: pass
M["carbon"] = mat("carbon_pill", (0.03, 0.03, 0.03), rough=0.8)
M["pad_A"] = mat("pad_A", PAL["trace"], rough=0.3, metal=0.6)
PAD_A_EMIT = M["pad_A"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
M["pad_A"].node_tree.nodes.get("Principled BSDF").inputs["Emission Color"].default_value = (1.0, 0.85, 0.2, 1)
BTN_POS = {"A": (4.2, 0.2), "B": (5.1, 1.1), "X": (3.3, 1.1), "Y": (4.2, 2.0)}
buttons, domes, pills = {}, {}, {}
for n, (x, y) in BTN_POS.items():
    e = empty(f"Btn_{n}", (x, y, 1.05), parent=ROOT)
    cyl(f"Btn_{n}_Cap", (x, y, 1.05), 0.38, 0.45, f"btn_{n.lower()}", 12, 0.08, parent=e)
    buttons[n] = e
    bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.04, major_segments=16, minor_segments=6, location=(x, y, 0.12))
    finish(bpy.context.object, "rubber", parent=ROOT).name = f"DomeRim_{n}"   # ring, so the pads stay visible
    domes[n] = cyl(f"RubberDome_{n}", (x, y, 0.35), 0.4, 0.35, "dome", 12, 0.12, parent=ROOT)
    pills[n] = cyl(f"CarbonPill_{n}", (x, y, 0.22), 0.17, 0.06, "carbon", 10, 0, parent=ROOT)
    pm = "pad_A" if n == "A" else "trace"
    for i, dx in enumerate((-0.2, 0.0, 0.2)):   # comb 1 fingers
        box(f"Pad_{n}_c1_{i}", (x + dx, y - 0.07, 0.1), (0.05, 0.36, 0.03), pm, 0, parent=ROOT)
    for i, dx in enumerate((-0.1, 0.1)):        # comb 2 fingers (interleaved)
        box(f"Pad_{n}_c2_{i}", (x + dx, y + 0.07, 0.1), (0.05, 0.36, 0.03), pm, 0, parent=ROOT)
    box(f"Pad_{n}_spine1", (x, y - 0.27, 0.1), (0.5, 0.05, 0.03), pm, 0, parent=ROOT)
    box(f"Pad_{n}_spine2", (x, y + 0.27, 0.1), (0.5, 0.05, 0.03), pm, 0, parent=ROOT)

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
    # left = heavy weight, slower; right = light weight, faster
    d.expression = ("max(0, min(frame, 1590) - 1300) * 0.9" if side == "L"
                    else "max(0, min(frame, 1590) - 1420) * 1.7")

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

# ================================================================= ANIMATION  (90 s timeline)
# Chapters (frames @24fps):
#  C1 hook 1-96 | C2 open 97-216 | C3 overview 217-384 | C4 button 385-672 | C5 chip 673-960
#  C6 sticks 961-1296 | C7 rumble 1297-1584 | C8 power 1585-1728 | C9 signal 1729-2016 | C10 rebuild 2017-2160
REBUILD0, REBUILD1 = 2017, 2090
key(ROOT, 1, rot=(0, 0, -25)); key(ROOT, 96, rot=(0, 0, 0)); key(ROOT, 2100, rot=(0, 0, 0)); key(ROOT, 2160, rot=(0, 0, 20))

# --- C2 faceplate + buttons lift away (A comes back alone in C4)
for o in [shell_t, dpad] + [buttons[n] for n in "BXY"]:
    p = o.location.copy()
    key(o, 97, loc=p); key(o, 150, loc=p + Vector((0, 0, 3))); key(o, 216, loc=p + Vector((0, 0, 45)))
    key(o, REBUILD0, loc=p + Vector((0, 0, 45))); key(o, REBUILD1, loc=p)
p = shell_b.location.copy()
key(shell_b, 150, loc=p); key(shell_b, 216, loc=p + Vector((0, 0, -1.8)))
key(shell_b, REBUILD0, loc=p + Vector((0, 0, -1.8))); key(shell_b, REBUILD1, loc=p)

# --- C3 exploded internals
def explode(o, off, t0=217, t1=270, back0=REBUILD0, back1=REBUILD1):
    p = o.location.copy()
    key(o, t0, loc=p); key(o, t1, loc=p + Vector(off)); key(o, back0, loc=p + Vector(off)); key(o, back1, loc=p)
explode(batt, (0, -4.5, -1.2))   # out to the front so it is never hidden in the shell
explode(motors["L"]["grp"], (-2.6, -0.6, 1.0))
explode(motors["R"]["grp"], (2.6, -0.6, 1.0))

# --- button press helper: cap + dome squash + pill contact + pad glow
A = buttons["A"]; ax, ay = BTN_POS["A"]
CAP_FULL, CAP_REST, CAP_DOWN = 1.05, 0.75, 0.63
def a_state(f, down, cap_up=CAP_REST):
    key(A, f, loc=(ax, ay, CAP_DOWN if down else cap_up))
    key(domes["A"], f, loc=(ax, ay, 0.29 if down else 0.35), scale=(1, 1, 0.657 if down else 1))
    key(pills["A"], f, loc=(ax, ay, 0.15 if down else 0.22))
    PAD_A_EMIT.default_value = 9.0 if down else 0.0
    PAD_A_EMIT.keyframe_insert("default_value", frame=f)
def a_press(f0, f1, hold=0, cap_up=CAP_REST):   # f0 start moving, f1 contact
    a_state(f0, False, cap_up); a_state(f1, True); a_state(f1 + hold, True); a_state(f1 + hold + (f1 - f0), False, cap_up)

# C1 quick press with faceplate on (cap only)
key(A, 1, loc=(ax, ay, CAP_FULL)); key(A, 56, loc=(ax, ay, CAP_FULL)); key(A, 62, loc=(ax, ay, 0.85)); key(A, 68, loc=(ax, ay, CAP_FULL))
key(A, 97, loc=(ax, ay, CAP_FULL)); key(A, 150, loc=(ax, ay, CAP_FULL + 3)); key(A, 216, loc=(ax, ay, CAP_FULL + 45))
key(A, 385, loc=(ax, ay, CAP_FULL + 45)); key(A, 425, loc=(ax, ay, CAP_REST))
a_state(1, False)                       # dome/pill/pad rest state
# C4 slow press, hold, release, then quick taps
a_press(450, 500, hold=79)              # contact 500-579, back up by 629
a_press(632, 638); a_press(650, 656)
# C9 press that drives the signal path
a_press(1740, 1748, hold=6); a_press(1895, 1900, hold=3)
key(A, REBUILD0, loc=(ax, ay, CAP_REST)); key(A, REBUILD1, loc=(ax, ay, CAP_FULL))

# --- C5 chip pops up, then scans every button (scan pulses chip -> pads)
explode(chip, (0, 0, 0.9), 690, 720, 930, 960)
CHIP_TOP = Vector((0, 1.0, 1.25))
scan = [cyl(f"ScanPulse_{n}", (0, 1, 1.25), 0.09, 0.08, "signal", 8, 0, parent=ROOT) for n in BTN_POS]
for i, (n, (x, y)) in enumerate(BTN_POS.items()):
    o = scan[i]; key(o, 1, loc=CHIP_TOP, scale=(0, 0, 0))
    for c in range(736 + i * 4, 916, 16):
        key(o, c - 1, loc=CHIP_TOP, scale=(0, 0, 0)); key(o, c, loc=CHIP_TOP, scale=(1, 1, 1))
        key(o, c + 8, loc=(x, y, 0.2), scale=(1, 1, 1)); key(o, c + 9, loc=(x, y, 0.2), scale=(0, 0, 0))

# --- C6 left stick tilt sequence (rx = up/down, ry = left/right), wipers follow
L = sticks["L"]
STICK_KEYS = [(961, 0, 0), (990, 0, 0), (1025, 0, 22), (1055, 0, 0), (1085, 0, -22), (1115, 0, 0),
              (1150, -22, 0), (1180, 0, 0), (1210, 22, 0), (1240, 0, 0),
              (1252, -15, 15), (1262, 15, 15), (1272, 15, -15), (1282, -15, -15), (1292, 0, 0)]
for f, rx, ry in STICK_KEYS:
    key(L["piv"], f, rot=(rx, ry, 0)); key(L["wx"], f, rot=(ry * 4, 90, 0)); key(L["wy"], f, rot=(90, rx * 4, 0))

# --- C8 power pulses battery -> board
BAT_TOP, BOARD_PT = Vector((0, -5.1, -1.5)), Vector((0, -0.6, 0.1))
power = [cyl(f"PowerPulse_{i}", BAT_TOP, 0.12, 0.1, "signal", 8, 0, parent=ROOT) for i in range(2)]
for i, o in enumerate(power):
    key(o, 1, loc=BAT_TOP, scale=(0, 0, 0))
    for c in range(1620 + i * 10, 1715, 20):
        key(o, c - 1, loc=BAT_TOP, scale=(0, 0, 0)); key(o, c, loc=BAT_TOP, scale=(1, 1, 1))
        key(o, c + 12, loc=BOARD_PT, scale=(1, 1, 1)); key(o, c + 13, loc=BOARD_PT, scale=(0, 0, 0))

# --- C9 signal path: pad -> trace -> chip -> antenna -> wireless rings
path = [(ax, ay, 0.15), (2.6, 0.2, 0.15), (2.6, 1.0, 0.15), (0.0, 1.0, 0.55), (-1.8, 1.3, 0.15), (-1.8, 2.75, 0.15)]
key(pulse, 1, loc=path[0], scale=(0, 0, 0))
def run_pulse(f, step):
    key(pulse, f - 1, loc=path[0], scale=(0, 0, 0)); key(pulse, f, loc=path[0], scale=(1, 1, 1))
    for pt in path[1:]:
        f += step; key(pulse, f, loc=pt, scale=(1, 1, 1))
    key(pulse, f + 2, loc=path[-1], scale=(0, 0, 0))
    return f
def run_rings(f0):
    for i, r in enumerate(rings):
        s = f0 + i * 7
        key(r, s, scale=(0, 0, 0)); key(r, s + 1, scale=(0.3, 0.3, 0.3)); key(r, s + 20, scale=(3.5, 3.5, 3.5)); key(r, s + 21, scale=(0, 0, 0))
for r in rings: key(r, 1, scale=(0, 0, 0))
run_rings(run_pulse(1758, 14))   # slow, explained step by step
run_rings(run_pulse(1906, 5))    # real-speed feel

# ================================================================= CAMERA + LIGHTS
cam_target = empty("CamTarget", (0, 0, 0))
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 32; cam_d.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("Camera", cam_d); scn.collection.objects.link(cam); scn.camera = cam
tt = cam.constraints.new("TRACK_TO"); tt.target = cam_target; tt.track_axis = "TRACK_NEGATIVE_Z"; tt.up_axis = "UP_Y"

SHOTS = [  # frame, camera location, look-at target
    (1,    (7, -29, 17),   (0, 0, 0)),        # C1 hero
    (56,   (4, -22, 13),   (2, 0, 0.5)),      #    push toward A
    (96,   (0, -28, 20),   (0, 0, 1.5)),      # C2 pull back for lift
    (216,  (2, -25, 22),   (0, 0.3, 0)),      #    internals revealed
    (300,  (-11, -22, 15), (0, 0, -0.5)),     # C3 orbit exploded view
    (384,  (11, -22, 13),  (0, 0, -0.5)),
    (425,  (5.0, -3.6, 1.3), (4.2, 0.2, 0.4)),  # C4 button macro, low side view
    (560,  (4.7, -3.1, 0.75), (4.2, 0.2, 0.32)),
    (672,  (5.2, -3.5, 1.1), (4.2, 0.2, 0.4)),
    (705,  (-3, -8, 8),    (0, 1, 0.8)),      # C5 chip close
    (735,  (2, -12, 14),   (2.2, 0.9, 0.4)),  #    chip + buttons, scan
    (930,  (1.5, -11, 14), (2.2, 0.9, 0.4)),
    (990,  (-6, -10, 10),  (-2.2, -1.4, 0.6)),  # C6 stick macro
    (1150, (-8, -8, 9),    (-2.2, -1.4, 0.6)),
    (1296, (-5, -11, 9),   (-2.2, -1.4, 0.6)),
    (1325, (-15, -11, 6),  (-8.2, -3.0, 0.2)),  # C7 left motor (heavy)
    (1410, (-16, -6, 5),   (-8.2, -3.0, 0.2)),
    (1440, (15, -11, 6),   (8.2, -3.0, 0.2)),   #    right motor (light)
    (1500, (16, -6, 5),    (8.2, -3.0, 0.2)),
    (1584, (0, -30, 14),   (0, -1, -0.5)),      #    both
    (1620, (5, -14, 2),    (0, -3.5, -0.9)),    # C8 battery (pulled out to the front)
    (1728, (-5, -14, 3),   (0, -3.0, -0.6)),
    (1745, (0.8, -7, 24),  (1.0, 1.4, 0)),      # C9 top-down signal path
    (2016, (0.0, -6, 24),  (0.6, 1.4, 0)),
    (2090, (6, -29, 17),   (0, 0, 0)),          # C10 rebuild
    (2160, (0, -25, 13),   (0, 0, 0)),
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
    r.engine = "CYCLES"; scn.cycles.samples = 12; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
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
ANCHORS = [  # label, object, first frame, last frame
    ("BUTTON A", "Btn_A_Cap", 1, 96), ("FACEPLATE", "Shell_Top_Plate", 100, 180),
    ("CIRCUIT BOARD", "PCB_Board", 230, 300), ("BATTERY", "Battery", 265, 384),
    ("RUMBLE MOTOR", "MotorL_Can", 290, 384), ("MAIN CHIP", "MCU_Chip", 310, 384),
    ("ANALOGUE STICK", "StickR_Cap", 330, 384),
    ("BUTTON CAP", "Btn_A_Cap", 430, 672), ("RUBBER DOME", "RubberDome_A", 445, 672),
    ("CARBON PILL", "CarbonPill_A", 470, 672), ("COPPER PADS", "DomeRim_A", 490, 672),
    ("MICROCONTROLLER", "MCU_Chip", 705, 960),
    ("ANALOGUE STICK", "StickL_Cap", 995, 1296), ("X POTENTIOMETER", "StickL_PotX", 1015, 1296),
    ("Y POTENTIOMETER", "StickL_PotY", 1140, 1296),
    ("MOTOR", "MotorL_Can", 1330, 1420), ("HEAVY WEIGHT", "MotorL_Weight", 1345, 1420),
    ("MOTOR", "MotorR_Can", 1445, 1500), ("LIGHT WEIGHT", "MotorR_Weight", 1455, 1500),
    ("LI-ION BATTERY", "Battery", 1625, 1728),
    ("BUTTON A", "Btn_A_Cap", 1745, 1790), ("CHIP", "MCU_Chip", 1790, 2010), ("RADIO / USB", "Antenna", 1820, 2016),
]
def export_labels(path):
    data, stick = {}, {}
    piv = bpy.data.objects["StickL_Pivot"]
    for f in range(1, END + 1):
        scn.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for label, obj, a, b in ANCHORS:
            if not (a <= f <= b): continue
            o = bpy.data.objects[obj].evaluated_get(dg)
            co = world_to_camera_view(scn, scn.camera.evaluated_get(dg), o.matrix_world.translation)
            data.setdefault(str(f), []).append([label, round(co.x, 4), round(1 - co.y, 4)])
        if 961 <= f <= 1296:
            stick[str(f)] = [round(math.degrees(piv.rotation_euler[0]), 2), round(math.degrees(piv.rotation_euler[1]), 2)]
    with open(path, "w") as fh: json.dump({"labels": data, "stick": stick}, fh)
if LABELS_JSON:
    export_labels(LABELS_JSON)

scn.frame_set(1)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
if DO_RENDER:
    bpy.ops.render.render(animation=True)
print("ITO001 scene built.")
