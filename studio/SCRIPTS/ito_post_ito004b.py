"""ITO004b microwave (cel): HUD / captions / callouts over the Three.js frames.
usage: python3 ito_post_ito004.py START END OUT.mp4"""
import sys, os, json, math, subprocess, glob
import numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
from ito_post_cel import sm, pop, layer, paste_c, pill, F, INK, WHITE, CY, MG, YE, RD
W, H = 1080, 1920
FR = os.path.join(P.ROOT, "RENDERS/frames_ito004b")
INFO = {}
for p in glob.glob(os.path.join(FR, "an_*.json")): INFO.update({int(k): v for k, v in json.load(open(p)).items()})
CAP = [
 (1, 120, ["HOW DOES A", "MICROWAVE HEAT", "ONLY THE FOOD?"], [WHITE, WHITE, YE], 84, 380),
 (136, 240, ["LET'S OPEN IT UP"], [YE], 84, 1500),
 (245, 330, ["A MAGNETRON", "MAKES MICROWAVES"], [WHITE, MG], 84, 1500),
 (331, 400, ["A METAL TUBE GUIDES", "THEM INTO THE BOX"], [WHITE, MG], 78, 1500),
 (401, 478, ["2.45 BILLION WAVES", "EVERY SECOND"], [YE, WHITE], 84, 1500),
 (485, 560, ["FOOD IS FULL OF", "WATER MOLECULES"], [WHITE, CY], 84, 1500),
 (561, 650, ["THE WAVES FLIP THEM", "BACK AND FORTH"], [WHITE, MG], 78, 1500),
 (651, 758, ["ALL THAT JIGGLING", "= HEAT"], [WHITE, RD], 84, 1500),
 (765, 880, ["THE WAVES MAKE", "HOT AND COLD SPOTS"], [WHITE, RD], 78, 1500),
 (881, 998, ["SO THE PLATE SPINS", "THE FOOD THROUGH THEM"], [WHITE, YE], 78, 1500),
 (1005, 1090, ["THE DOOR HAS", "A METAL MESH"], [WHITE, CY], 84, 1500),
 (1091, 1168, ["HOLES TOO SMALL", "FOR 12 CM WAVES"], [WHITE, YE], 84, 1500),
 (1171, 1199, ["ALMOST..."], [WHITE], 104, 1500),
 (1200, 1230, ["DING!"], [YE], 150, 1500),
 (1231, 1260, ["FOLLOW FOR MORE", "INSIDE THE OBJECT"], [WHITE, MG], 78, 1500),
]
CHAP = [(241, "CH 1 \u00b7 WHERE DO THE WAVES COME FROM?", MG), (481, "CH 2 \u00b7 WHY DOES FOOD GET HOT?", YE),
        (761, "CH 3 \u00b7 WHY DOES THE PLATE SPIN?", CY), (1001, "CH 4 \u00b7 WHY DON'T THEY ESCAPE?", RD)]
CALL = [  # f0, f1, anchor, text, colour, pill x, pill y
 (180, 240, "mag", "MAGNETRON", MG, 60, 420), (200, 240, "trf", "TRANSFORMER", YE, 560, 1250),
 (250, 330, "mag", "MAGNETRON", MG, 60, 420), (270, 330, "trf", "HIGH VOLTAGE", YE, 560, 1250),
 (335, 478, "wg", "WAVEGUIDE", MG, 60, 420),
 (490, 560, "mol", "WATER MOLECULE", CY, 60, 420),
 (770, 880, "hs", "HOT SPOT", RD, 60, 420), (790, 880, "cold", "COLD SPOT", CY, 560, 1250),
 (1010, 1090, "sheet", "DOOR MESH", CY, 60, 420), (1030, 1168, "mw", "MICROWAVES", MG, 560, 1250), (1100, 1168, "lit", "LIGHT GETS OUT", YE, 60, 1250),
]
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
            t = (f - f0) / 8; fade = 1 - sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 1260 else 1
            paste_c(ov, layer(("c4", f0), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, pop(t) if (t < 1 and f0 > 1) else 1, fade)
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
    if 401 <= f <= 478: pill(d, 600, 150, "2.45 GHz", 40, YE, INK + (235,), 24)
    if 561 <= f <= 758: pill(d, 560, 150, "SLOWED WAY DOWN", 40, MG, INK + (235,), 24)
    if 651 <= f <= 758:
        tc = int(20 + 55 * sm((f - 651) / 100)); pill(d, 60, 1250, f"TEMP: {tc}\u00b0C", 56, RD, INK + (240,), 28)
    if 761 <= f <= 1000:
        pill(d, 560, 150, "PLATE: STOPPED" if f <= 880 else "PLATE: SPINNING", 40, RD if f <= 880 else YE, INK + (235,), 24)
    return ov
CUTS = {120: .3, 121: .4, 240: .4, 241: .8, 480: .6, 481: 1.0, 482: .5, 760: .6, 761: 1.0, 762: .5, 1000: .6, 1001: 1.0, 1002: .5, 1170: .6, 1171: 1.0, 1172: .5}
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
    if f in CUTS: out = out * (1 - 0.7 * CUTS[f]) + 255 * 0.7 * CUTS[f] * (1 if f in (481, 761, 1001, 1171) else 0.6)
    if 1200 <= f <= 1202: out = out * 0.75 + 255 * 0.25
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    a, b, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    for f in range(a, b + 1):
        p.stdin.write(frame(f).tobytes())
        if f % 150 == 0: print("post", f, flush=True)
    p.stdin.close(); p.wait(); print("done", a, b)
