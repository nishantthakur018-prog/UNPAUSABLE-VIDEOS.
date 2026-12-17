"""
INSIDE THE OBJECT - STYLE SAMPLE S01: How does a gaming mouse work?  (60 s, 30 fps, 120 BPM => 15 frames/beat, 60/bar)
New "v2" style: real-life POV hook, speed HUD (slow-mo as story), beat-synced cuts, motion blur, macro DOF,
numbered question chapters, escalating finale, seamless loop back to the opening shot.
Shots (frames): S1 POV hook 1-120 | S2 too fast -> 64x slower 121-240 | S3 ch1 sensor 241-600 | S4 ch2 click 601-960
                S5 ch3 wheel 961-1260 | S6 x-ray finale 2->16 clicks/s 1261-1560 | S7 back to real speed + loop 1561-1800
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd())
from ito_core import *
from mathutils import Vector, Quaternion
import bmesh

ROOTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
scn = setup(fps=30, end=1800)
BEAT = 15

def img_mat(name, path, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path); tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if emit:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = 0.8
    M[name] = m; return m

def plane(name, loc, size, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, parent=parent)

def sphere(name, loc, scale, m, seg=12, rings=8, parent=None, top_half=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if top_half:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.001], context="VERTS")
        bm.to_mesh(o.data); bm.free()
    return finish(o, m, parent=parent)

def limb(name, a, b, r, m):
    """cylinder with origin at a, pointing at empty placed at b (follows it)"""
    a, b = Vector(a), Vector(b); L = (b - a).length
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=L, location=(0, 0, L / 2))
    o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True)
    o.location = a; finish(o, m)
    tgt = empty(name + "_Target", b)
    c = o.constraints.new("DAMPED_TRACK"); c.target = tgt; c.track_axis = "TRACK_Z"
    return o, tgt

# ------------------------------------------------------------------ materials
mat("wood", (0.42, 0.24, 0.13), rough=0.7)
mat("keycap", (0.86, 0.84, 0.80))
mat("skin", (0.93, 0.68, 0.52), rough=0.6)
mat("hair", (0.22, 0.12, 0.07), rough=0.8)
mat("hoodie", (0.16, 0.30, 0.72), rough=0.8)
mat("phones", (0.85, 0.15, 0.2), rough=0.4)
mat("shell", (0.10, 0.10, 0.13), rough=0.35)
SHELL = M["shell"]; SHELL_ALPHA = SHELL.node_tree.nodes.get("Principled BSDF").inputs["Alpha"]
for a, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
    try: setattr(SHELL, a, v)
    except Exception: pass
mat("rgb", (1.0, 0.2, 0.8), emit=6)
mat("led_red", (1.0, 0.05, 0.05), emit=25)
mat("beam", (1.0, 0.1, 0.1), emit=12, alpha=0.5)
mat("lens", (0.7, 0.9, 1.0), rough=0.05, alpha=0.4)
mat("smoke", (0.6, 0.6, 0.7), rough=0.3, alpha=0.3)
mat("ir_beam", (0.2, 1.0, 0.9), emit=0.0, alpha=0.6)
mat("hit", (1.0, 0.95, 0.4), emit=15)
mat("xhair", (0.2, 1.0, 0.9), emit=12)
mat("leaf", PAL["trace"], rough=0.3, metal=0.6, emit_col=(1.0, 0.85, 0.2))
img_mat("screen", os.path.join(ROOTDIR, "TEXTURES/s01_game_screen.png"), emit=2.5)
img_mat("pad", os.path.join(ROOTDIR, "TEXTURES/s01_mousepad.png"))

# ------------------------------------------------------------------ room / desk / monitor / player
box("Desk", (0, 0, -0.1), (9, 7, 0.2), "wood", 0.02)
MX, MY = 0.75, -1.3
pad = box("Mousepad", (MX - 0.1, MY + 0.2, 0.01), (2.6, 3.0, 0.02), "pad", 0.0)
box("Monitor_Bezel", (0, 1.6, 1.45), (3.5, 0.15, 2.1), "case_dark", 0.05)
plane("Monitor_Screen", (0, 1.51, 1.47), (3.3, 1.86), "screen", rot=(90, 0, 0))
box("Monitor_Neck", (0, 1.75, 0.25), (0.25, 0.15, 0.6), "case_dark", 0.03)
box("Monitor_Foot", (0, 1.7, 0.02), (1.2, 0.6, 0.04), "case_dark", 0.03)
xh = empty("Crosshair", (-0.7, 1.49, 1.3))
box("XH_H", (-0.7, 1.49, 1.3), (0.16, 0.01, 0.025), "xhair", 0, parent=xh)
box("XH_V", (-0.7, 1.49, 1.3), (0.025, 0.01, 0.16), "xhair", 0, parent=xh)
hit = plane("HitFlash", (0.5, 1.49, 1.55), (0.35, 0.35), "hit", rot=(90, 45, 0))
# keyboard (left)
box("Keyboard", (-0.9, -1.4, 0.05), (2.0, 0.75, 0.1), "case_dark", 0.03)
box("Keyboard_RGB", (-0.9, -1.4, 0.0), (2.04, 0.79, 0.02), "rgb", 0)
for i in range(14):
    for j in range(4):
        box(f"KB_k{i}_{j}", (-1.75 + i * 0.13, -1.62 + j * 0.15, 0.12), (0.1, 0.11, 0.05), "keycap", 0)
# player (seen from behind)
sphere("Head", (0, -3.6, 1.15), (0.4, 0.42, 0.46), "skin")
sphere("Hair", (0, -3.62, 1.2), (0.43, 0.45, 0.47), "hair", top_half=False)
torus("Headphone_Band", (0, -3.6, 1.2), 0.46, 0.04, "phones", rot=(0, math.radians(90), 0))
cyl("Headphone_L", (-0.45, -3.6, 1.1), 0.17, 0.12, "phones", 12, 0.02, rot=(0, math.radians(90), 0))
cyl("Headphone_R", (0.45, -3.6, 1.1), 0.17, 0.12, "phones", 12, 0.02, rot=(0, math.radians(90), 0))
sphere("Shoulders", (0, -3.75, 0.35), (1.0, 0.45, 0.5), "hoodie")
cyl("Neck", (0, -3.65, 0.75), 0.16, 0.3, "skin", 8, 0)

# ------------------------------------------------------------------ the mouse (generic gaming mouse)
MOUSE = empty("MOUSE", (MX, MY, 0.02))
sh = sphere("Mouse_Shell", (MX, MY, 0.05), (0.62, 1.15, 0.45), SHELL, seg=16, rings=10, parent=MOUSE, top_half=True)
torus("Mouse_RGBRing", (MX, MY, 0.06), 1.0, 0.025, "rgb", parent=MOUSE)
bpy.data.objects["Mouse_RGBRing"].scale = (0.62, 1.15, 1)
box("Mouse_Base", (MX, MY, 0.04), (1.2, 2.2, 0.05), "smoke", 0.05, parent=MOUSE)
btnL = empty("BtnL", (MX - 0.29, MY + 0.62, 0.43), parent=MOUSE)
box("BtnL_Plate", (MX - 0.29, MY + 0.62, 0.43), (0.5, 0.85, 0.06), "red", 0.03, parent=btnL)
btnR = empty("BtnR", (MX + 0.29, MY + 0.62, 0.43), parent=MOUSE)
box("BtnR_Plate", (MX + 0.29, MY + 0.62, 0.43), (0.5, 0.85, 0.06), SHELL, 0.03, parent=btnR)
box("Mouse_PCB", (MX, MY, 0.1), (0.95, 1.8, 0.04), "pcb", 0.01, parent=MOUSE)
box("Mouse_MCU", (MX + 0.15, MY - 0.45, 0.15), (0.25, 0.25, 0.06), "chip", 0.01, parent=MOUSE)
# optical sensor block: LED (angled), lens, sensor chip
box("Sensor_Chip", (MX, MY - 0.05, 0.2), (0.3, 0.3, 0.1), "chip", 0.01, parent=MOUSE)
cyl("Sensor_Lens", (MX, MY - 0.05, 0.08), 0.12, 0.08, "lens", 12, 0, parent=MOUSE)
led = cyl("Sensor_LED", (MX - 0.28, MY - 0.05, 0.12), 0.05, 0.08, "led_red", 8, 0, rot=(0, math.radians(-40), 0), parent=MOUSE)
beam_in = cyl("Beam_In", (MX - 0.14, MY - 0.05, 0.065), 0.04, 0.3, "beam", 8, 0, rot=(0, math.radians(-62), 0), parent=MOUSE)
beam_in.scale = (1.6, 1.6, 1)
beam_up = cyl("Beam_Up", (MX, MY - 0.05, 0.06), 0.05, 0.1, "beam", 8, 0, parent=MOUSE)
spot = cyl("Beam_Spot", (MX, MY - 0.05, 0.025), 0.1, 0.005, "led_red", 12, 0, parent=MOUSE)
# microswitches under both buttons
SW = {}
for side, sx in (("L", -0.29), ("R", 0.29)):
    o = (MX + sx, MY + 0.62, 0.0)
    SW[side] = {"house": box(f"Switch{side}_Housing", (o[0], o[1], 0.22), (0.34, 0.2, 0.18), "smoke", 0.01, parent=MOUSE),
                "plunger": box(f"Switch{side}_Plunger", (o[0], o[1], 0.34), (0.07, 0.07, 0.08), "white", 0, parent=MOUSE),
                "pivot": empty(f"Switch{side}_LeafPivot", (o[0] - 0.13, o[1], 0.2), parent=MOUSE)}
    SW[side]["leaf"] = box(f"Switch{side}_Leaf", (o[0], o[1], 0.26), (0.26, 0.06, 0.012), "leaf", 0, parent=SW[side]["pivot"])
    box(f"Switch{side}_Contact", (o[0] + 0.12, o[1], 0.16), (0.04, 0.06, 0.04), "metal", 0, parent=MOUSE)
# scroll wheel + optical encoder
WHEEL_O = Vector((MX, MY + 0.62, 0.36))
wheel = empty("Wheel", WHEEL_O, parent=MOUSE)
cyl("Wheel_Tyre", tuple(WHEEL_O), 0.17, 0.12, "rubber", 16, 0.02, rot=(0, math.radians(90), 0), parent=wheel)
disc_o = WHEEL_O + Vector((0.14, 0, 0))
cyl("Encoder_Disc", tuple(disc_o), 0.13, 0.02, "metal", 16, 0, rot=(0, math.radians(90), 0), parent=wheel)
for i in range(8):
    a = i * math.pi / 4
    box(f"Encoder_Tooth{i}", tuple(disc_o + Vector((0, 0.1 * math.cos(a), 0.1 * math.sin(a)))), (0.03, 0.05, 0.05), "chip", 0, parent=wheel)
box("Encoder_Emitter", tuple(disc_o + Vector((0, -0.02, -0.22))), (0.06, 0.06, 0.1), "case_light", 0.01, parent=MOUSE)
irb = cyl("Encoder_Beam", tuple(disc_o + Vector((0, 0.0, -0.1))), 0.012, 0.24, "ir_beam", 6, 0, parent=MOUSE)
cable = cyl("Mouse_Cable", (MX, MY + 2.4, 0.06), 0.05, 2.6, "rubber", 8, 0, rot=(math.radians(90), 0, 0), parent=MOUSE)
# hand on the mouse + arm from shoulder
hand = sphere("Hand", (MX, MY - 0.2, 0.55), (0.45, 0.55, 0.22), "skin", parent=MOUSE)
arm, arm_t = limb("Arm", (0.55, -3.55, 0.55), (MX, MY - 0.55, 0.45), 0.13, "hoodie")
set_parent(arm_t, MOUSE)
arml, arml_t = limb("ArmL", (-0.55, -3.55, 0.55), (-0.9, -1.75, 0.2), 0.13, "hoodie")
sphere("HandL", (-0.9, -1.7, 0.2), (0.3, 0.35, 0.15), "skin")

# ------------------------------------------------------------------ animation
for o in (hand, arm):
    key(o, 1, scale=1); key(o, 128, scale=1); key(o, 132, scale=0); key(o, 1590, scale=0); key(o, 1600, scale=1)
# S1: flick + click on the target
key(MOUSE, 1, loc=(MX, MY, 0.02)); key(MOUSE, 40, loc=(MX - 0.12, MY, 0.02)); key(MOUSE, 45, loc=(MX + 0.25, MY + 0.03, 0.02))
key(MOUSE, 120, loc=(MX + 0.25, MY + 0.03, 0.02))
key(xh, 1, loc=(-0.7, 1.49, 1.3)); key(xh, 40, loc=(-0.9, 1.49, 1.28)); key(xh, 45, loc=(0.5, 1.49, 1.55)); key(xh, 1800, loc=(0.5, 1.49, 1.55))
key(hit, 1, scale=0); key(hit, 59, scale=0); key(hit, 61, scale=1.4); key(hit, 70, scale=0)
# S2: the same flick replayed 64x slower (mouse glides back slowly)
key(MOUSE, 150, loc=(MX - 0.12, MY, 0.02)); key(MOUSE, 240, loc=(MX + 0.1, MY + 0.01, 0.02))
key(MOUSE, 1500, loc=(MX + 0.1, MY + 0.01, 0.02)); key(MOUSE, 1640, loc=(MX + 0.25, MY + 0.03, 0.02))
# X-ray: shell fades to see-through during the chapters, back to solid for the loop
for f, a in ((1, 1.0), (235, 1.0), (260, 0.22), (1560, 0.22), (1620, 1.0)):
    SHELL_ALPHA.default_value = a; SHELL_ALPHA.keyframe_insert("default_value", frame=f)
# beams only visible in ch1 (and faintly after)
for o in (beam_in, beam_up, spot):
    key(o, 1, scale=0); key(o, 300, scale=0); key(o, 320, scale=1); key(o, 600, scale=1); key(o, 615, scale=0)
# ch1: LED flashing at "photo" rate (visual shutter)
LM = M["led_red"]; inp = LM.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
for f in range(300, 600, 4):
    inp.default_value = 30; inp.keyframe_insert("default_value", frame=f); inp.default_value = 10; inp.keyframe_insert("default_value", frame=f + 2)

# button press helper (cap, plunger, leaf snaps over at actuation, leaf glows)
LEAF = M["leaf"]
emit_key(LEAF, 1, 0)
def press(side, f0, fa, hold, fu, glow=9):
    b = btnL if side == "L" else btnR; s = SW[side]; bp = b.location.copy(); pp = s["plunger"].location.copy()
    key(b, f0, loc=bp); key(b, fa, loc=bp - Vector((0, 0, 0.05))); key(b, fa + hold, loc=bp - Vector((0, 0, 0.05))); key(b, fu, loc=bp)
    key(s["plunger"], f0, loc=pp); key(s["plunger"], fa, loc=pp - Vector((0, 0, 0.05))); key(s["plunger"], fa + hold, loc=pp - Vector((0, 0, 0.05))); key(s["plunger"], fu, loc=pp)
    key(s["pivot"], fa - 1, rot=(0, -6, 0)); key(s["pivot"], fa, rot=(0, 14, 0)); key(s["pivot"], fa + hold, rot=(0, 14, 0)); key(s["pivot"], fa + hold + 1, rot=(0, -6, 0))
    if side == "L":
        emit_key(LEAF, fa - 1, 0); emit_key(LEAF, fa, glow); emit_key(LEAF, fa + hold, glow); emit_key(LEAF, fa + hold + 1, 0)
for side in "LR": key(SW[side]["pivot"], 1, rot=(0, -6, 0))
press("L", 55, 59, 3, 66)                       # S1 click on target (real speed)
press("L", 660, 720, 60, 800, glow=10)          # ch2 slow press: snap at 720 (CLICK!)
press("L", 860, 866, 4, 874); press("L", 905, 909, 3, 915)
CLICKS = [59, 720, 866, 909]
# finale 1261-1560: 2/s, 4/s, 8/s, 16/s (each 75 frames = 2.5 s)
f = 1265
for step, n_per_s in ((7.5 * 2, 2), (7.5, 4), (3.75, 8), (1.875, 16)):
    end = f + 75
    t = f
    while t < end - 2:
        fa = int(round(t)); press("L", fa - 1, fa, 1 if n_per_s >= 8 else 2, fa + (2 if n_per_s >= 8 else 4), glow=8)
        CLICKS.append(fa); t += step
    f = end
CLICKS.append(1700)
press("L", 1696, 1700, 3, 1706)

# ch3 wheel: notched steps of 22.5 deg every 12 frames, beam blinks when a tooth blocks it
IRM = M["ir_beam"]; irin = IRM.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
key(wheel, 1, rot=(0, 0, 0))
steps = []
ang = 0.0; f = 1000
while f < 1250:
    key(wheel, f, rot=(ang, 0, 0)); ang -= 22.5; key(wheel, f + 4, rot=(ang, 0, 0)); steps.append(f + 4)
    irin.default_value = 0 if (len(steps) % 2) else 14; irin.keyframe_insert("default_value", frame=f + 4)
    f += 12 if f < 1150 else 6
irin.default_value = 0; irin.keyframe_insert("default_value", frame=1262)
key(wheel, 1262, rot=(ang, 0, 0))

# finale pulses: switch -> chip -> cable, with wireless-style rings at the cable end
pulse = cyl("SignalPulse", (0, 0, 0), 0.07, 0.05, "signal", 8, 0); key(pulse, 1, scale=0)
P0 = Vector((MX - 0.29, MY + 0.62 + 0.03, 0.25))
path = [P0, Vector((MX + 0.15, MY + 0.3, 0.2)), Vector((MX + 0.15, MY - 0.45, 0.22)), Vector((MX, MY + 1.15, 0.12)), Vector((MX, MY + 3.4, 0.1))]
def run_pulse(f, step):
    key(pulse, f - 1, loc=tuple(path[0]), scale=0); key(pulse, f, loc=tuple(path[0]), scale=1)
    for pt in path[1:]:
        f += step; key(pulse, f, loc=tuple(pt), scale=1)
    key(pulse, f + 1, loc=tuple(path[-1]), scale=0)
for c in (1266, 1296, 1341, 1371, 1416, 1446, 1491, 1521):
    run_pulse(c, 5 if c < 1400 else 3)

# ------------------------------------------------------------------ camera (cuts on bars, whips with motion blur)
POV = ((0.3, -6.7, 2.55), (0.35, 0.4, 0.85))
SHOTS = [
    (1,    *POV),
    (40,   (0.32, -6.5, 2.5), (0.4, 0.4, 0.85)),         # tiny push-in on the flick
    (120,  (0.35, -6.3, 2.45), (0.45, 0.3, 0.8)),
    (135,  (MX + 1.6, MY - 2.2, 0.9), (MX, MY, 0.3)),    # whip down to the mouse (motion blur)
    (240,  (MX + 1.2, MY - 1.7, 0.6), (MX, MY, 0.25)),   # slow glide 64x slower
    (270,  (MX + 0.1, MY - 1.5, 0.36), (MX, MY - 0.05, 0.06)),   # ch1 side x-ray of the sensor at desk level
    (480,  (MX + 0.05, MY - 1.2, 0.3), (MX, MY - 0.05, 0.05)),
    (600,  (MX + 0.1, MY - 1.35, 0.34), (MX, MY - 0.05, 0.06)),
    (630,  (MX - 1.45, MY + 0.35, 0.36), (MX - 0.29, MY + 0.62, 0.27)),   # ch2 switch macro
    (800,  (MX - 1.2, MY + 0.45, 0.32), (MX - 0.29, MY + 0.62, 0.26)),
    (960,  (MX - 1.4, MY + 0.35, 0.38), (MX - 0.29, MY + 0.62, 0.27)),
    (990,  (MX + 1.25, MY + 0.15, 0.55), (MX + 0.1, MY + 0.62, 0.3)),     # ch3 wheel + encoder
    (1250, (MX + 1.05, MY + 0.35, 0.5), (MX + 0.1, MY + 0.62, 0.28)),
    (1275, (MX + 0.05, MY + 0.25, 6.0), (MX, MY + 0.55, 0.0)),            # finale top-down x-ray
    (1555, (MX + 0.05, MY + 0.3, 5.2), (MX, MY + 0.55, 0.0)),
    (1600, (MX + 2.2, MY - 2.6, 1.4), (MX, MY, 0.3)),                     # pull back out
    (1680, (0.35, -6.3, 2.45), (0.45, 0.3, 0.8)),
    (1800, *POV),                                                         # == frame 1 -> seamless loop
]
cam = camera(SHOTS, lens=26)
cam.data.dof.use_dof = True
cam.data.dof.focus_object = bpy.data.objects["CamTarget"]
for f, fs in ((1, 16), (130, 16), (140, 3.5), (240, 3.5), (262, 5.0), (600, 5.0), (625, 6.0), (960, 6.0), (985, 8.0), (1255, 8.0), (1270, 22), (1800, 22)):
    cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
# lens: wider for the room, longer for macros
for f, l in ((1, 26), (130, 26), (140, 40), (1260, 40), (1272, 32), (1580, 32), (1640, 26)):
    cam.data.lens = l; cam.data.keyframe_insert("lens", frame=f)

lights(MOUSE)
# monitor glow onto the player + warm desk lamp
def area(name, loc, e, col, size, tgt):
    d = bpy.data.lights.new(name, "AREA"); d.energy = e; d.color = col; d.size = size
    o = bpy.data.objects.new(name, d); scn.collection.objects.link(o); o.location = loc
    c = o.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
area("MonitorGlow", (0, 1.2, 1.5), 300, (0.7, 0.4, 1.0), 3.0, bpy.data.objects["Head"])
area("DeskLamp", (2.8, -0.5, 3.0), 250, (1.0, 0.75, 0.45), 1.5, MOUSE)
world(); render_settings()
scn.render.use_motion_blur = True; scn.render.motion_blur_shutter = 0.6
scn.cycles.samples = 8
scn.cycles.max_bounces = 4; scn.cycles.diffuse_bounces = 2; scn.cycles.glossy_bounces = 2
scn.cycles.transmission_bounces = 2; scn.cycles.transparent_max_bounces = 8
scn.view_settings.exposure = -0.8
for l in bpy.data.lights:
    if l.name in ('Key','Fill','Rim_Cyan','Rim_Magenta'): l.energy *= 0.45

ANCHORS = [
    ("LED", "Sensor_LED", 320, 600), ("LENS", "Sensor_Lens", 340, 600), ("CAMERA SENSOR", "Sensor_Chip", 360, 600),
    ("MICROSWITCH", "SwitchL_Housing", 640, 960), ("METAL LEAF", "SwitchL_Leaf", 680, 960), ("PLUNGER", "SwitchL_Plunger", 660, 960),
    ("SCROLL WHEEL", "Wheel_Tyre", 995, 1260), ("SLOTTED DISC", "Encoder_Disc", 1010, 1260), ("LIGHT BEAM", "Encoder_Beam", 1030, 1260),
    ("SWITCH", "SwitchL_Housing", 1285, 1555), ("CHIP", "Mouse_MCU", 1285, 1555), ("SENSOR", "Sensor_Chip", 1300, 1555), ("CABLE", "Mouse_Cable", 1320, 1555),
]
def extra(f):
    return {"clicks": sum(1 for c in CLICKS if c <= f), "steps": sum(1 for s in steps if s <= f)}
finish_run(ANCHORS, extra)
print("S01 built")
