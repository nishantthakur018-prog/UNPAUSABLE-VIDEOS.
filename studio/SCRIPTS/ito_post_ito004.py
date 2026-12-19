"""ITO004 TV remote (cel): HUD / captions / callouts / spectrum + phone-camera overlays over the Three.js frames.
usage: python3 ito_post_ito004.py START END OUT.mp4"""
import sys, os, json, math, subprocess, glob
import numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
from ito_post_cel import sm, pop, layer, paste_c, pill, F, INK, WHITE, CY, MG, YE, RD
W, H = 1080, 1920
FR = os.path.join(P.ROOT, "RENDERS/frames_ito004")
INFO = {}
for p in glob.glob(os.path.join(FR, "an_*.json")): INFO.update({int(k): v for k, v in json.load(open(p)).items()})
CAP = [
 (1, 120, ["YOUR REMOTE FLASHES", "A LIGHT YOU", "CAN'T SEE"], [WHITE, WHITE, YE], 84, 1430),
 (136, 240, ["LET'S OPEN IT UP"], [YE], 84, 1480),
 (245, 335, ["EVERY BUTTON SITS", "ON A RUBBER DOME"], [WHITE, CY], 78, 1480),
 (336, 399, ["PRESS IT..."], [WHITE], 104, 1480),
 (400, 470, ["A CARBON PILL", "TOUCHES 2 TRACES"], [WHITE, YE], 78, 1480),
 (471, 538, ["CIRCUIT CLOSED", "= BUTTON PRESSED"], [CY, WHITE], 78, 1480),
 (545, 640, ["THE CHIP TURNS IT", "INTO A CODE"], [WHITE, MG], 78, 1480),
 (641, 740, ["AN INFRARED LED", "BLINKS THE CODE OUT"], [WHITE, MG], 78, 1480),
 (741, 838, ["38,000 FLASHES", "EVERY SECOND"], [YE, WHITE], 84, 1480),
 (845, 938, ["YOUR EYES", "SEE NOTHING"], [WHITE, RD], 84, 1480),
 (945, 1078, ["BUT YOUR PHONE", "CAMERA CAN"], [WHITE, MG], 84, 1480),
 (1085, 1185, ["A SENSOR IN THE TV", "READS THE CODE"], [WHITE, CY], 78, 1480),
 (1188, 1230, ["TV ON!"], [YE], 150, 1480),
 (1233, 1258, ["CHANNEL UP!"], [YE], 104, 1480),
 (1262, 1300, ["NOW YOU KNOW."], [WHITE], 104, 1480),
 (1301, 1350, ["FOLLOW FOR MORE", "INSIDE THE OBJECT"], [WHITE, MG], 78, 1480),
]
CHAP = [(241, "CH 1 \u00b7 WHAT DOES A PRESS DO?", CY), (541, "CH 2 \u00b7 HOW DOES IT TALK?", MG),
        (841, "CH 3 \u00b7 WHY CAN'T YOU SEE IT?", RD), (1081, "CH 4 \u00b7 HOW DOES THE TV KNOW?", YE)]
CALL = [  # f0, f1, anchor, text, colour, pill x, pill y
 (190, 240, "keypad", "RUBBER KEYPAD", MG, 60, 420), (205, 240, "pcb", "CIRCUIT BOARD", CY, 60, 1180), (215, 240, "chip", "CHIP", YE, 640, 560),
 (255, 538, "dome", "RUBBER DOME", CY, 60, 420), (300, 538, "pill", "CARBON PILL", YE, 600, 560), (400, 538, "traces", "GOLD TRACES", YE, 60, 1200),
 (548, 640, "chip", "CHIP", MG, 60, 420), (645, 838, "led", "IR LED", MG, 60, 420),
 (1090, 1187, "recv", "IR SENSOR", RD, 60, 420),
]
CODE = "1 0 1 1 0 0 1 0"
SPEC = [(148, 0, 211), (75, 0, 255), (0, 120, 255), (0, 220, 120), (255, 230, 0), (255, 130, 0), (230, 20, 20)]
def overlay(f):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    info = INFO.get(f, {"an": {}, "stage": 0, "bp": 0, "led": 0})
    pill(d, 50, 150, "@unpausable3d", 34, MG, INK + (170,), 22)
    for c0, txt, col in CHAP:
        if c0 <= f < c0 + 110:
            t = f - c0; x = -900 + 970 * sm(t / 12)
            if t > 98: x = 70 - 1000 * sm((t - 98) / 12)
            pill(d, x, 240, txt, 46, col, INK + (240,), 28)
    for f0, f1, lines, cols, size, y in CAP:
        if f0 <= f <= f1:
            t = (f - f0) / 8; fade = 1 - sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 1350 else 1
            paste_c(ov, layer(("c4", f0), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, pop(t) if t < 1 else 1, fade)
    for f0, f1, key, txt, col, px, py in CALL:
        if f0 <= f <= f1 and key in info["an"]:
            ax, ay = info["an"][key]
            if not (40 < ax < W - 40 and 280 < ay < 1650): continue
            t = sm((f - f0) / 8); box = pill(d, px, py, txt, 40, col, INK + (240,), 24)
            cx = box[2] if ax > box[2] else (box[0] if ax < box[0] else (box[0] + box[2]) / 2)
            cy = (box[1] + box[3]) / 2 if (ax > box[2] or ax < box[0]) else (box[3] if ay > box[3] else box[1])
            ex, ey = cx + (ax - cx) * t, cy + (ay - cy) * t
            d.line([(cx, cy), (ex, ey)], fill=col + (255,), width=7)
            if t > 0.95: d.ellipse([ax - 15, ay - 15, ax + 15, ay + 15], fill=col + (255,), outline=INK + (255,), width=4)
    if 136 <= f <= 240: pill(d, 60, 1720, "GENERIC MODEL", 34, WHITE, INK + (200,), 20)
    # CH2: the code
    if 560 <= f <= 838:
        n = min(len(CODE), int((f - 560) / 4) + 1); txt = "CODE: " + CODE[:n]
        box = pill(d, 60, 1240, txt, 56, MG, INK + (240,), 28)
        if f >= 641 and info.get("led"): d.rounded_rectangle((box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8), radius=30, outline=MG + (255,), width=6)
    if 741 <= f <= 838:
        n = int((f - 741) / 30 * 38000); pill(d, 560, 150, f"FLASHES: {n:,}", 40, YE, INK + (235,), 24)
    # CH3a: the spectrum (your eyes)
    if 845 <= f <= 938:
        a = sm((f - 845) / 10); x0, y0, bw, bh = 90, 470, 640, 90
        for i in range(bw):
            u = i / (bw - 1) * (len(SPEC) - 1); k = min(int(u), len(SPEC) - 2); w = u - k
            c = tuple(int(SPEC[k][j] * (1 - w) + SPEC[k + 1][j] * w) for j in range(3))
            d.line([(x0 + i, y0), (x0 + i, y0 + bh)], fill=c + (int(255 * a),))
        d.rectangle((x0 + bw, y0, x0 + bw + 260, y0 + bh), fill=(20, 10, 40, int(235 * a)), outline=WHITE + (int(200 * a),), width=3)
        d.rectangle((x0, y0, x0 + bw + 260, y0 + bh), outline=WHITE + (int(255 * a),), width=4)
        d.text((x0 + 150, y0 - 66), "WHAT EYES SEE", font=F[40], fill=WHITE + (int(255 * a),), stroke_width=6, stroke_fill=INK + (255,))
        d.text((x0 + bw + 14, y0 + 22), "INFRARED", font=F[40], fill=RD + (int(255 * a),))
        if f >= 870:
            b = sm((f - 870) / 8); ax = x0 + bw + 130
            d.polygon([(ax - 26, y0 + bh + 60), (ax + 26, y0 + bh + 60), (ax, y0 + bh + 14)], fill=YE + (int(255 * b),))
            d.text((W - 60 - d.textlength("YOUR REMOTE: ~940 nm", font=F[40]), y0 + bh + 70), "YOUR REMOTE: ~940 nm", font=F[40], fill=YE + (int(255 * b),), stroke_width=6, stroke_fill=INK + (255,))
    # CH3b: phone camera viewfinder
    if 945 <= f <= 1078:
        m, L_, c = 70, 120, WHITE + (230,)
        for (x, y, sx, sy) in ((m, 360, 1, 1), (W - m, 360, -1, 1), (m, 1380, 1, -1), (W - m, 1380, -1, -1)):
            d.line([(x, y), (x + sx * L_, y)], fill=c, width=8); d.line([(x, y), (x, y + sy * L_)], fill=c, width=8)
        if (f // 15) % 2 == 0: d.ellipse((m + 10, 390, m + 46, 426), fill=RD + (255,))
        d.text((m + 60, 384), "REC", font=F[40], fill=WHITE + (255,), stroke_width=5, stroke_fill=INK + (255,))
        pill(d, 560, 150, "PHONE CAMERA", 40, MG, INK + (235,), 24)
    if 1085 <= f <= 1258:
        pill(d, 560, 150, f"TV: {'ON  CH ' + str(info.get('ch', 7)) if info.get('tv') else 'OFF'}", 40, YE if info.get('tv') else WHITE, INK + (235,), 24)
    return ov
CUTS = {120: .3, 121: .4, 240: .4, 241: .8, 540: .6, 541: 1.0, 542: .5, 840: .6, 841: 1.0, 842: .5, 1080: .6, 1081: 1.0, 1082: .5, 1260: .6, 1261: 1.0, 1262: .5}
def load(f):
    pad = f"{f:04d}"; subs = sorted(glob.glob(os.path.join(FR, f"b{pad}_*.jpg")))
    im = np.mean([cv2.imread(p).astype(np.float32) for p in subs], axis=0).astype(np.uint8) if subs else cv2.imread(os.path.join(FR, f"f{pad}.jpg"))
    if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return im
def frame(f):
    im = load(f); bp = INFO.get(f, {}).get("bp", 0)
    if f in CUTS: im = P.zoom_blur(im, 0.10 * CUTS[f] + 0.02)
    if 121 <= f <= 135: im = P.zoom_blur(im, 0.05)
    if bp > 0.05: im = cv2.addWeighted(im, 1.0, np.full_like(im, 255), 0.04 * bp, 0)
    rgba = np.array(overlay(f)); a = rgba[:, :, 3:4].astype(np.float32) / 255
    out = im.astype(np.float32) * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a
    if f in CUTS: out = out * (1 - 0.7 * CUTS[f]) + 255 * 0.7 * CUTS[f] * (1 if f in (541, 841, 1081, 1261) else 0.6)
    if 400 <= f <= 402 or 1188 <= f <= 1190: out = out * 0.75 + 255 * 0.25
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    a, b, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    for f in range(a, b + 1):
        p.stdin.write(frame(f).tobytes())
        if f % 150 == 0: print("post", f, flush=True)
    p.stdin.close(); p.wait(); print("done", a, b)
