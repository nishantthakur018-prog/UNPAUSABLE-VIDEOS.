import sys, os, math, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
W, H = 1080, 1920
P.FR = os.path.join(P.ROOT, "RENDERS/frames_engine")
INFO = {}
for fn in ("an_1.json", "an_901.json"):
    p = os.path.join(P.FR, fn)
    if os.path.exists(p): INFO.update({int(k): v for k, v in json.load(open(p)).items()})
WH, CY, MG, YE, RD, INK = P.WHITE, P.CY, P.MG, P.YE, P.RD, P.INK
OR = (255, 138, 61); GR = (170, 176, 205)
CAP = [
 (1, 58, ["WHAT HAPPENS INSIDE", "A V12 ENGINE?"], [WH, YE], 84, 400),
 (1, 58, ["IT BANGS 800+ TIMES", "EVERY SECOND"], [WH, RD], 70, 1560),
 (59, 90, ["800+ EXPLOSIONS", "EVERY SECOND"], [YE, WH], 104, 400),
 (91, 150, ["STROKE 1: INTAKE", "AIR + FUEL COME IN"], [CY, WH], 70, 1560),
 (151, 210, ["STROKE 2: COMPRESSION", "SQUEEZE IT TIGHT"], [YE, WH], 70, 1560),
 (211, 270, ["STROKE 3: POWER", "SPARK = BANG!"], [OR, WH], 70, 1560),
 (271, 330, ["STROKE 4: EXHAUST", "BURNT GAS GOES OUT"], [GR, WH], 70, 1560),
 (331, 420, ["THE BANG PUSHES", "THE PISTON DOWN"], [WH, YE], 84, 1560),
 (421, 490, ["THE ROD TURNS", "THE CRANKSHAFT"], [WH, MG], 84, 1560),
 (491, 545, ["UP-DOWN BECOMES", "SPIN"], [WH, CY], 84, 1560),
 (546, 570, ["NOW MULTIPLY", "BY 12"], [WH, YE], 104, 1500),
 (571, 700, ["12 CYLINDERS", "IN A V SHAPE"], [WH, CY], 84, 1560),
 (701, 880, ["ONE CRANKSHAFT", "COLLECTS ALL 12 BANGS"], [WH, MG], 70, 1560),
 (881, 1140, ["A NEW BANG EVERY", "1/6 OF A TURN"], [WH, YE], 84, 1560),
 (1141, 1250, ["NOW SPEED IT UP"], [WH], 84, 1560),
 (1251, 1500, ["WATCH THE RPM"], [YE], 84, 1560),
 (1501, 1650, ["850 EXPLOSIONS", "EVERY SECOND"], [RD, WH], 104, 1450),
 (1651, 1735, ["NOW YOU KNOW", "HOW IT WORKS"], [WH, CY], 84, 1450),
 (1741, 1800, ["FOLLOW FOR MORE", "INSIDE THE OBJECT"], [WH, MG], 78, 1450),
]
CHAP = [(91, "CH 1 \u00b7 THE 4 STROKES", CY), (331, "CH 2 \u00b7 UP-DOWN TO SPIN", MG), (571, "CH 3 \u00b7 MAKE IT 12", YE), (1141, "CH 4 \u00b7 HOW FAST?", RD)]
CALL = [
 (95, 150, "vi", "INTAKE VALVE", CY, 60, 520, "l"), (211, 270, "plug", "SPARK PLUG", WH, 60, 520, "l"), (275, 330, "ve", "EXHAUST VALVE", OR, 540, 520, "l"),
 (155, 330, "piston", "PISTON", YE, 60, 1000, "l"), (100, 330, "cam", "CAMSHAFT", MG, 540, 440, "l"),
 (335, 420, "piston", "PISTON", YE, 60, 1000, "l"), (425, 490, "rod", "CONNECTING ROD", YE, 60, 1000, "l"), (495, 570, "crank", "CRANKSHAFT", MG, 60, 1000, "l"),
 (575, 700, "bankA", "BANK A \u00b7 6 CYL", CY, 60, 520, "l"), (575, 700, "bankB", "BANK B \u00b7 6 CYL", MG, 540, 520, "l"),
 (705, 880, "crank", "CRANKSHAFT", MG, 60, 520, "l"), (705, 880, "piston", "PISTON", YE, 540, 1000, "l"),
]
ORDER = [7, 3, 9, 2, 8, 1, 12, 4, 10, 5, 11, 6]
def overlay(f):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    info = INFO.get(f, {"an": {}, "psi": 0, "thH": 0, "thV": 0, "spd": 0, "hero": False})
    P.pill(d, 50, 150, "@unpausable3d", 34, MG, INK + (170,), 22)
    for c0, txt, col in CHAP:
        if c0 <= f < c0 + 110:
            t = f - c0; x = -700 + 770 * P.sm(t / 12)
            if t > 98: x = 70 - 900 * P.sm((t - 98) / 12)
            P.pill(d, x, 240, txt, 46, col, INK + (240,), 28)
    for f0, f1, lines, cols, size, y in CAP:
        if f0 <= f <= f1:
            t = (f - f0) / 8; fade = 1 - P.sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 1800 else 1
            P.paste_c(ov, P.layer(("cap", f0, y), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, P.pop(t) if t < 1 else 1, fade)
    for f0, f1, key, txt, col, px, py, side in CALL:
        if f0 <= f <= f1 and key in info["an"]:
            ax, ay = info["an"][key]
            if not (40 < ax < W - 40 and 300 < ay < 1650): continue
            t = P.sm((f - f0) / 8); box = P.pill(d, px, py, txt, 40, col, INK + (240,), 24)
            cx = box[2] if ax > box[2] else (box[0] if ax < box[0] else (box[0] + box[2]) / 2)
            cy = (box[1] + box[3]) / 2 if (ax > box[2] or ax < box[0]) else (box[3] if ay > box[3] else box[1])
            ex, ey = cx + (ax - cx) * t, cy + (ay - cy) * t
            d.line([(cx, cy), (ex, ey)], fill=col + (255,), width=7)
            if t > .95: d.ellipse([ax - 15, ay - 15, ax + 15, ay + 15], fill=col + (255,), outline=INK + (255,), width=4)
    if 91 <= f <= 570:
        psi = info["psi"]; cur = {0: 2, 1: 3, 2: 0, 3: 1}[int(psi // 180) % 4]
        if f <= 330:
            x = 60
            for i, (n, c) in enumerate((("INTAKE", CY), ("COMPRESS", YE), ("POWER", OR), ("EXHAUST", GR))):
                b = P.pill(d, x, 330, n, 34, c if i == cur else (110, 100, 150), INK + ((245,) if i == cur else (150,)), 20); x = b[2] + 16
        P.pill(d, 650, 150, f"BANGS: {int(info['thH'] // 720)}", 40, OR, INK + (235,), 24)
        if psi < 40 and f >= 200:
            t = psi / 12; P.paste_c(ov, P.layer("bang", ["BANG!"], 220, [YE], 18), W / 2, 760, P.pop(t) if t < 1 else 1, 1 - P.sm((psi - 28) / 12))
    if 881 <= f <= 1140:
        k = int(((info["thV"] - 30) % 720) // 60)
        for i in range(12):
            x = 70 + (i % 6) * 160; y = 1700 + (i // 6) * 95
            on = (i == k)
            d.rounded_rectangle((x, y, x + 140, y + 78), radius=18, fill=(OR if on else (50, 36, 96)) + (240,), outline=(WH if on else (120, 100, 170)) + (255,), width=5 if on else 3)
            d.text((x + 70, y + 39), str(ORDER[i]), font=P.F[46], fill=(INK if on else (200, 190, 230)) + (255,), anchor="mm")
        P.pill(d, 560, 150, "FIRING ORDER", 40, OR, INK + (235,), 24)
    if 1141 <= f <= 1700:
        rpm = min(8500, info["spd"] * 283.3); bw = 900; x0 = 90; y0 = 1700
        P.pill(d, 560, 150, f"{int(rpm):,} RPM", 40, RD if rpm > 7500 else YE, INK + (235,), 24)
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + 46), radius=22, fill=INK + (230,), outline=WH + (255,), width=4)
        d.rounded_rectangle((x0 + 6, y0 + 6, x0 + 6 + (bw - 12) * rpm / 8500, y0 + 40), radius=18, fill=(RD if rpm > 7500 else YE) + (255,))
        d.text((90, 1760), f"{int(rpm / 10)} BANGS PER SECOND", font=P.F[40], fill=WH + (255,), stroke_width=6, stroke_fill=INK + (255,))
        d.text((90, 1815), "SLOWED DOWN 57x SO YOU CAN SEE IT", font=P.F[34], fill=GR + (255,), stroke_width=5, stroke_fill=INK + (255,))
    return ov
CUTS = {90: .3, 91: 1.0, 92: .5, 570: .3, 571: 1.0, 572: .5}
def frame(f):
    im = P.load(f); bp = INFO.get(f, {}).get("bp", 0)
    if f in CUTS: im = P.zoom_blur(im, 0.10 * CUTS[f] + 0.02)
    if 58 <= f <= 62: im = P.zoom_blur(im, 0.07)
    if bp > 0.05: im = cv2.addWeighted(im, 1.0, np.full_like(im, 255), 0.05 * bp, 0)
    rgba = np.array(overlay(f)); a = rgba[:, :, 3:4].astype(np.float32) / 255
    out = im.astype(np.float32) * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a
    if f in CUTS: out = out * (1 - 0.7 * CUTS[f]) + 255 * 0.7 * CUTS[f] * (1 if f in (91, 571) else 0.6)
    fl = {61: .8, 62: .5, 63: .25}.get(f, 0); out = out * (1 - fl) + 255 * fl
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    a, b, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    for f in range(a, b + 1): pr.stdin.write(frame(f).tobytes())
    pr.stdin.close(); pr.wait(); print("done", a, b)
