"""
INSIDE THE OBJECT - Episode 002: How does a mechanical keyboard work?  (75 s, 30 fps)
Generic keyboard + generic MX-style switch (not any brand's product).
Run: blender -b -P ito_002_keyboard.py -- --save ../BLENDER_PROJECTS/ITO_002_keyboard_v001.blend --labels ../RENDERS/labels_002.json
     add --render --out /abs/path/RENDERS/frames_002/f_   to render (360x640 pixel look)
Chapters @30fps: C1 hook 1-120 | C2 open 121-270 | C3 one switch exploded 271-480 | C4 press + actuation 481-900
                 C5 linear/tactile/clicky 901-1260 | C6 key matrix + diodes 1261-1650 | C7 to computer 1651-1950 | C8 rebuild 1951-2250
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd())
from ito_core import *
from mathutils import Vector

scn = setup(fps=30, end=2250)
mat("smoke", (0.55, 0.55, 0.65), rough=0.3, alpha=0.28)
mat("keycap", (0.86, 0.84, 0.80))
mat("keycap_acc", (0.90, 0.18, 0.20))
mat("keycap_acc2", (0.98, 0.80, 0.10))

ROOT = empty("KEYBOARD_ROOT")
# ================================================================ KEYBOARD
box("Case_Bottom", (0, 0, -0.45), (13.0, 5.4, 0.8), "case_dark", 0.2, parent=ROOT)
box("PCB_Board", (0, 0, 0.0), (12.4, 5.0, 0.1), "pcb", 0.02, parent=ROOT)
COLS, ROWS = 12, 4
def kpos(c, r): return ((c - 5.5) * 1.0, (r - 1.5) * 1.0 - 0.3)
ROW_M = [mat(f"row_{r}", PAL["trace"], rough=0.3, metal=0.6, emit_col=(0.1, 1.0, 0.95)) for r in range(ROWS)]
COL_M = [mat(f"col_{c}", PAL["trace"], rough=0.3, metal=0.6, emit_col=(1.0, 0.3, 0.8)) for c in range(COLS)]
for r in range(ROWS):
    box(f"Row_{r}", (0, kpos(0, r)[1] - 0.3, 0.065), (12.0, 0.07, 0.02), ROW_M[r], 0, parent=ROOT)
for c in range(COLS):
    box(f"Col_{c}", (kpos(c, 0)[0] + 0.3, -0.3, 0.075), (0.07, 4.0, 0.02), COL_M[c], 0, parent=ROOT)
HERO = (5, 1)
mat("hero_sw", PAL["case_dark"], emit_col=(1.0, 0.25, 0.3))
caps, small_sw = {}, {}
for c in range(COLS):
    for r in range(ROWS):
        x, y = kpos(c, r)
        cyl(f"Diode_{c}_{r}", (x + 0.3, y - 0.3, 0.12), 0.06, 0.28, "chip", 8, 0, rot=(0, math.radians(90), 0), parent=ROOT)
        small_sw[(c, r)] = box(f"Sw_{c}_{r}", (x, y, 0.25), (0.62, 0.62, 0.32), "hero_sw" if (c, r) == HERO else "case_dark", 0.04, parent=ROOT)
        box(f"Stem_{c}_{r}", (x, y, 0.47), (0.2, 0.2, 0.14), "blue", 0, parent=ROOT)
        m = "keycap_acc" if (c, r) in ((0, 3), (11, 0)) else ("keycap_acc2" if (c, r) == (11, 2) else "keycap")
        caps[(c, r)] = box(f"Keycap_{c}_{r}", (x, y, 0.72), (0.88, 0.88, 0.4), m, 0.08, parent=ROOT)
frame_parts = [box("Frame_F", (0, -2.55, 0.35), (13.0, 0.3, 0.5), "case_light", 0.08, parent=ROOT),
               box("Frame_B", (0, 2.55, 0.35), (13.0, 0.3, 0.5), "case_light", 0.08, parent=ROOT),
               box("Frame_L", (-6.35, 0, 0.35), (0.3, 5.4, 0.5), "case_light", 0.08, parent=ROOT),
               box("Frame_R", (6.35, 0, 0.35), (0.3, 5.4, 0.5), "case_light", 0.08, parent=ROOT)]
chip = box("MCU_Chip", (3.5, 2.0, 0.12), (1.0, 0.55, 0.14), "chip", 0.02, parent=ROOT)
usb = box("USB_Port", (0, 2.5, 0.2), (0.9, 0.5, 0.3), "metal", 0.04, parent=ROOT)
cable = cyl("USB_Cable", (0, 4.3, 0.2), 0.13, 3.4, "rubber", 8, 0, rot=(math.radians(90), 0, 0), parent=ROOT)
SCREEN = empty("Screen", (0, 7.6, 1.9))
box("Screen_Body", (0, 7.6, 1.9), (5.0, 0.25, 3.2), "case_dark", 0.1, parent=SCREEN)
box("Screen_Face", (0, 7.46, 1.9), (4.6, 0.05, 2.8), "screen", 0, parent=SCREEN)
mat("letter", (1.0, 0.85, 0.25), emit=6)
letter = text("Letter_A", (0, 7.4, 1.45), "A", 1.6, "letter")
key(SCREEN, 1, scale=0); key(SCREEN, 1700, scale=0); key(SCREEN, 1730, scale=1); key(SCREEN, 1950, scale=1); key(SCREEN, 1980, scale=0)
key(letter, 1, scale=0)

# ================================================================ SWITCH BUILDER (big, explained)
class Switch:
    def __init__(s, name, O, stem_col, kind):
        s.O = Vector(O); s.kind = kind
        s.grp = empty(f"{name}", O)
        P = lambda dx, dy, dz: tuple(s.O + Vector((dx, dy, dz)))
        s.leaf_m = mat(f"leaf_{name}", PAL["trace"], rough=0.3, metal=0.6, emit_col=(1.0, 0.85, 0.2))
        s.parts = {}
        s.parts["pcb"] = box(f"{name}_PCB", P(0, 0, -0.25), (2.4, 2.4, 0.1), "pcb", 0.02, parent=s.grp)
        cyl(f"{name}_Diode", P(0.85, -0.85, -0.13), 0.07, 0.35, "chip", 8, 0, rot=(0, math.radians(90), 0), parent=s.parts["pcb"])
        for i, dx in enumerate((-0.35, 0.35)):
            cyl(f"{name}_Pin{i}", P(dx, 0.3, -0.12), 0.05, 0.3, "metal", 6, 0, parent=s.grp)
        s.parts["base"] = box(f"{name}_BottomHousing", P(0, 0, 0.25), (1.4, 1.4, 0.5), "case_dark", 0.05, parent=s.grp)
        s.parts["top"] = box(f"{name}_TopHousing", P(0, 0, 0.73), (1.4, 1.4, 0.46), "smoke", 0.05, parent=s.grp)
        s.parts["fixed"] = box(f"{name}_FixedLeaf", P(0.36, -0.56, 0.4), (0.12, 0.03, 0.6), s.leaf_m, 0, parent=s.grp)
        s.parts["pivot"] = empty(f"{name}_LeafPivot", P(0.12, -0.56, 0.1), parent=s.grp)
        s.parts["moving"] = box(f"{name}_MovingLeaf", P(0.12, -0.56, 0.4), (0.12, 0.03, 0.6), s.leaf_m, 0, parent=s.parts["pivot"])
        s.parts["spring"] = empty(f"{name}_Spring", P(0, 0, 0.1), parent=s.grp)
        for i in range(6):
            torus(f"{name}_Coil{i}", P(0, 0, 0.14 + i * 0.105), 0.2, 0.025, "metal", parent=s.parts["spring"])
        s.parts["stem"] = empty(f"{name}_Stem", P(0, 0, 0.9), parent=s.grp)
        box(f"{name}_StemBody", P(0, 0, 0.86), (0.55, 0.55, 0.36), stem_col, 0.03, parent=s.parts["stem"])
        box(f"{name}_StemCrossA", P(0, 0, 1.2), (0.13, 0.48, 0.36), stem_col, 0, parent=s.parts["stem"])
        box(f"{name}_StemCrossB", P(0, 0, 1.2), (0.48, 0.13, 0.36), stem_col, 0, parent=s.parts["stem"])
        s.leg = box(f"{name}_StemLeg", P(0.06, -0.5, 0.62), (0.09, 0.1, 0.42), stem_col, 0, parent=s.parts["stem"])
        if kind == "tactile":
            box(f"{name}_Bump", P(0.13, -0.5, 0.62), (0.08, 0.1, 0.12), stem_col, 0, parent=s.parts["stem"])
        if kind == "clicky":
            s.parts["jacket"] = box(f"{name}_ClickJacket", P(0, 0, 0.63), (0.68, 0.68, 0.14), "white", 0.02, parent=s.grp)
        s.parts["cap"] = box(f"{name}_Keycap", P(0, 0, 1.62), (1.8, 1.8, 0.62), "keycap", 0.12, parent=s.grp)
        s.base = {k: v.location.copy() for k, v in s.parts.items()}
        s.leaf_state(1, False); emit_key(s.leaf_m, 1, 0)

    def leaf_state(s, f, closed):
        key(s.parts["pivot"], f, rot=(0, 12 if closed else -10, 0))
    def travel(s, f, t):  # t in units (0.4 = full 4 mm), spring follows
        for k in ("stem", "cap"):
            key(s.parts[k], f, loc=s.base[k] - Vector((0, 0, t)))
        key(s.parts["spring"], f, scale=(1, 1, 1 - t / 0.4 * 0.69))
    def press(s, f0, hold=20, speed=1.0, actuate_glow=True):
        """f0 start; 2 mm (actuation) at fa; 4 mm at fb; release after hold"""
        fa = f0 + int(18 * speed); fb = fa + int(12 * speed); fr = fb + hold; fe = fr + int(14 * speed)
        s.travel(f0, 0); s.travel(fa, 0.2); s.travel(fb, 0.4); s.travel(fr, 0.4); s.travel(fe, 0)
        s.leaf_state(fa - 1, False); s.leaf_state(fa, True); s.leaf_state(fr + int(8 * speed) - 1, True); s.leaf_state(fr + int(8 * speed), False)
        emit_key(s.leaf_m, fa - 1, 0); emit_key(s.leaf_m, fa, 9 if actuate_glow else 0)
        emit_key(s.leaf_m, fr + int(8 * speed) - 1, 9 if actuate_glow else 0); emit_key(s.leaf_m, fr + int(8 * speed), 0)
        if "jacket" in s.parts:   # jacket snaps down right at actuation (the click)
            jb = s.base["jacket"]
            key(s.parts["jacket"], fa - 2, loc=jb); key(s.parts["jacket"], fa, loc=jb - Vector((0, 0, 0.18)))
            key(s.parts["jacket"], fr + 4, loc=jb - Vector((0, 0, 0.18))); key(s.parts["jacket"], fr + 10, loc=jb)
        return fa, fb, fe

BIG_O = (0, -7.5, 0.8)
BIG = Switch("BigSwitch", BIG_O, "blue", "linear")
for o in (BIG.grp,):
    key(o, 1, scale=0); key(o, 300, scale=0); key(o, 345, scale=1); key(o, 880, scale=1); key(o, 905, scale=0)

# C3 explode the big switch vertically (345-420), hold, close up (440-475)
EXPL = {"cap": (0, 0, 2.6), "stem": (0, 0, 1.6), "spring": (0, 0, 0.75), "top": (0, 0, 0.55),
        "fixed": (0.9, 0, 0), "pivot": (-0.9, 0, 0), "base": (0, 0, -0.05), "pcb": (0, 0, -0.5)}
for k, off in EXPL.items():
    o = BIG.parts[k]; b = BIG.base[k]
    key(o, 350, loc=b); key(o, 410, loc=b + Vector(off)); key(o, 440, loc=b + Vector(off)); key(o, 475, loc=b)

# C4 slow press, hold, release, then 2 quick taps
BIG.press(520, hold=170, speed=4.0)          # actuation ~592, bottom ~640, hold to ~810
BIG.press(830, hold=4, speed=0.7); BIG.press(858, hold=3, speed=0.6)

# C5 three switch types
TYPES = empty("Types", (0, -7.5, 0.8))
SW_T = [Switch("Linear", (-2.4, -7.5, 0.8), "red", "linear"),
        Switch("Tactile", (0, -7.5, 0.8), "brown", "tactile"),
        Switch("Clicky", (2.4, -7.5, 0.8), "blue", "clicky")]
for s in SW_T: set_parent(s.grp, TYPES)
key(TYPES, 1, scale=0); key(TYPES, 905, scale=0); key(TYPES, 935, scale=0.8); key(TYPES, 1240, scale=0.8); key(TYPES, 1262, scale=0)
for i, s in enumerate(SW_T):
    for f0 in (960 + i * 75, 1180 + i * 8):
        s.press(f0, hold=12, speed=1.0)

# C6 matrix scan: columns light one after another; row 1 lights when col 5 is scanned while hero key is pressed
for m in COL_M + ROW_M: emit_key(m, 1, 0)
HERO_M = M["hero_sw"]; emit_key(HERO_M, 1, 0); emit_key(HERO_M, 1419, 0); emit_key(HERO_M, 1420, 6); emit_key(HERO_M, 1650, 6); emit_key(HERO_M, 1651, 0)
t = 1300
while t < 1630:
    for c in range(COLS):
        f = t + c * 3
        if f > 1640: break
        emit_key(COL_M[c], f - 1, 0); emit_key(COL_M[c], f, 10); emit_key(COL_M[c], f + 2, 10); emit_key(COL_M[c], f + 3, 0)
        if c == HERO[0] and f >= 1420:
            emit_key(ROW_M[HERO[1]], f - 1, 0); emit_key(ROW_M[HERO[1]], f, 10); emit_key(ROW_M[HERO[1]], f + 2, 10); emit_key(ROW_M[HERO[1]], f + 3, 0)
    t += COLS * 3

# C2 / C8 keycaps + frame lift off and return
for (c, r), o in caps.items():
    p = o.location.copy(); d = 0.08 * ((c * 7 + r * 3) % 10)
    key(o, 130 + int(d * 60), loc=p); key(o, 175 + int(d * 60), loc=p + Vector((0, 0, 3))); key(o, 240 + int(d * 40), loc=p + Vector((0, 0, 40)))
    key(o, 1975 + int(d * 40), loc=p + Vector((0, 0, 40))); key(o, 2045 + int(d * 40), loc=p)
for o in frame_parts:
    p = o.location.copy(); key(o, 140, loc=p); key(o, 230, loc=p + Vector((0, 0, 40))); key(o, 1985, loc=p + Vector((0, 0, 40))); key(o, 2060, loc=p)
# C1 hero keycap press (before lift) and C8 final press
hc = caps[HERO]; hp = hc.location.copy()
key(hc, 1, loc=hp); key(hc, 60, loc=hp); key(hc, 66, loc=hp - Vector((0, 0, 0.18))); key(hc, 74, loc=hp)
key(hc, 2140, loc=hp); key(hc, 2146, loc=hp - Vector((0, 0, 0.18))); key(hc, 2154, loc=hp)
key(ROOT, 1, rot=(0, 0, -12)); key(ROOT, 120, rot=(0, 0, 0)); key(ROOT, 2100, rot=(0, 0, 0)); key(ROOT, 2250, rot=(0, 0, 10))

# C7 signal: hero switch -> row trace -> chip -> USB -> cable -> screen, letter appears
pulse = cyl("SignalPulse", (0, 0, 0), 0.16, 0.12, "signal", 10, 0); key(pulse, 1, scale=0)
hx, hy = kpos(*HERO)
path = [(hx, hy, 0.35), (hx, hy - 0.3, 0.15), (3.5, hy - 0.3, 0.15), (3.5, 2.0, 0.3), (0, 2.3, 0.3), (0, 2.8, 0.25), (0, 6.0, 0.25), (0, 7.3, 1.9)]
def run_pulse(f, step):
    key(pulse, f - 1, loc=path[0], scale=0); key(pulse, f, loc=path[0], scale=1)
    for pt in path[1:]:
        f += step; key(pulse, f, loc=pt, scale=1)
    key(pulse, f + 2, loc=path[-1], scale=0); return f
fa = run_pulse(1690, 12); key(letter, fa, scale=0); key(letter, fa + 4, scale=1.15); key(letter, fa + 8, scale=1)
fb = run_pulse(1880, 4)
key(letter, 1950, scale=1); key(letter, 1975, scale=0)

# ================================================================ CAMERA / LIGHT / RENDER
SHOTS = [
    (1,    (17, -11, 11),   (0, 0, 0)),         # C1 hero 3/4, keyboard recedes diagonally
    (60,   (12, -10, 8),    (-0.5, -0.8, 0.5)), #    push to hero key
    (120,  (12, -11, 10),   (0, 0, 0.5)),       # C2 lift
    (270,  (9, -13, 9),     (0, -3, 1.0)),      # C3 big switch appears in front
    (345,  (3, -16, 4.0),   (0, -7.5, 1.8)),
    (420,  (-3, -18, 4.5),  (0, -7.5, 2.2)),    #    exploded, taller frame
    (480,  (1.8, -13.4, 2.3), (0, -7.5, 1.25)),  # C4 front macro of switch
    (700,  (1.0, -12.8, 1.9), (0.1, -7.6, 1.15)),
    (900,  (1.8, -13.4, 2.4), (0, -7.5, 1.25)),
    (935,  (7, -14, 4.5),   (0, -7.5, 1.2)),    # C5 three types, receding row
    (1240, (6, -13, 3.8),   (0, -7.5, 1.2)),
    (1290, (-3.5, -0.4, 19), (0, -0.4, 0)),     # C6 top-down, long axis vertical in frame
    (1640, (-3.0, -0.4, 18), (0, -0.2, 0)),
    (1680, (9, -6, 10),     (1.5, 1.5, 0.3)),   # C7 board + cable + screen
    (1800, (6, -3, 7),      (0, 5.5, 1.5)),
    (1950, (5, -2, 6),      (0, 6.5, 1.8)),
    (2060, (17, -11, 11),   (0, 0, 0)),         # C8 rebuild hero
    (2250, (13, -10, 8.5),  (-0.5, -0.5, 0.3)),
]
camera(SHOTS)
lights(ROOT)
world()
render_settings()

ANCHORS = [
    ("KEYCAP", "Keycap_5_1", 1, 120), ("KEYCAPS", "Keycap_2_2", 130, 210), ("SWITCH UNDER EVERY KEY", "Sw_7_1", 200, 270),
    ("KEYCAP", "BigSwitch_Keycap", 360, 480), ("STEM", "BigSwitch_StemBody", 375, 900), ("SPRING", "BigSwitch_Coil2", 390, 900),
    ("HOUSING", "BigSwitch_TopHousing", 405, 480), ("METAL LEAVES", "BigSwitch_FixedLeaf", 420, 900),
    ("LINEAR", "Linear_Keycap", 940, 1260), ("TACTILE", "Tactile_Keycap", 940, 1260), ("CLICKY", "Clicky_Keycap", 940, 1260),
    ("BUMP", "Tactile_Bump", 1030, 1110), ("CLICK JACKET", "Clicky_ClickJacket", 1110, 1180),
    ("ROW WIRE", "Row_0", 1300, 1640), ("COLUMN WIRE", "Col_9", 1300, 1640), ("PRESSED KEY", "Sw_5_1", 1425, 1540),
    ("DIODE", "Diode_8_2", 1545, 1650), ("CHIP", "MCU_Chip", 1310, 1650),
    ("CHIP", "MCU_Chip", 1690, 1780), ("USB", "USB_Port", 1740, 1830),
]
def extra(f):  # stem travel in mm for the HUD (C4 only)
    if 481 <= f <= 900:
        st = bpy.data.objects["BigSwitch_Stem"]
        return round((BIG.base["stem"].z - st.location.z) / 0.4 * 4.0, 2)
    return None
finish_run(ANCHORS, extra)
print("ITO002 built")
