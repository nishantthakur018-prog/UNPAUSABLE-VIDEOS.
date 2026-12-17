"""S01 gaming mouse, cel-shaded cut: composite HUD / captions / callouts / transitions over the Three.js frames.
usage: python3 ito_post_cel.py START END OUT.mp4   (renders frames START..END with an ffmpeg pipe)"""
import sys, os, json, math, subprocess, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FR = os.path.join(ROOT, "RENDERS/frames_cel")
W, H = 1080, 1920
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
F = {s: ImageFont.truetype(FONT, s) for s in (34, 40, 46, 56, 70, 78, 84, 104, 150, 220)}
INK = (18, 8, 38); WHITE = (255, 255, 255); CY = (53, 232, 255); MG = (255, 90, 208); YE = (255, 224, 102); RD = (240, 74, 74)
INFO = {}
for p in glob.glob(os.path.join(FR, "an_*.json")): INFO.update({int(k): v for k, v in json.load(open(p)).items()})

def sm(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def pop(t):          # 0..1 time -> scale with overshoot
    if t >= 1: return 1.0
    return 1 + 0.18 * math.sin(math.pi * min(1, t * 1.0)) * (1 - t) - (1 - sm(t * 1.6)) * 0.4 if t > 0 else 0.0

def text_layer(lines, size, colors, stroke=10, gap=1.08):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    ws = [d0.textlength(l, font=F[size]) for l in lines]
    w = int(max(ws)) + stroke * 4; h = int(size * gap * len(lines)) + stroke * 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - ws[i]) / 2; y = stroke * 2 + i * size * gap
        d.text((x + 5, y + 8), l, font=F[size], fill=INK + (255,), stroke_width=stroke, stroke_fill=INK + (255,))
        d.text((x, y), l, font=F[size], fill=colors[min(i, len(colors) - 1)] + (255,), stroke_width=stroke, stroke_fill=INK + (255,))
    return im
_cache = {}
def layer(key, *a, **k):
    if key not in _cache: _cache[key] = text_layer(*a, **k)
    return _cache[key]
def paste_c(ov, im, cx, cy, s=1.0, alpha=1.0):
    if s <= 0.02 or alpha <= 0: return
    if abs(s - 1) > 1e-3: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pill(d, x, y, text, size=40, col=CY, fill=INK + (235,), pad=26, anchor="l"):
    w = d.textlength(text, font=F[size]); h = size
    x0 = x if anchor == "l" else x - w - pad * 2
    box = (x0, y, x0 + w + pad * 2, y + h + pad * 1.1)
    d.rounded_rectangle(box, radius=26, fill=fill, outline=col + (255,), width=6)
    d.text((x0 + pad, y + pad * 0.45 - 4), text, font=F[size], fill=WHITE + (255,))
    return box

# ---------------- schedule
CAP = [  # f0, f1, lines, colours, size, y
 (1, 120, ["YOUR MOUSE CLICKS", "1,000,000 TIMES.", "HOW?"], [WHITE, WHITE, YE], 84, 1380),
 (136, 240, ["SLOW-MO:", "LET'S OPEN IT UP"], [YE, WHITE], 84, 1400),
 (270, 419, ["A TINY CAMERA", "FILMS YOUR DESK"], [WHITE, CY], 84, 1420),
 (420, 479, ["AN LED LIGHTS", "THE SURFACE"], [WHITE, RD], 84, 1420),
 (480, 539, ["12,000 PHOTOS", "EVERY SECOND"], [WHITE, YE], 84, 1420),
 (540, 598, ["THE CHIP SPOTS THE SHIFT", "SO THE CURSOR MOVES"], [WHITE, MG], 70, 1420),
 (604, 659, ["EVERY BUTTON HIDES", "A TINY SWITCH"], [WHITE, CY], 84, 1420),
 (660, 715, ["A BENT METAL SPRING", "HOLDS IT UP..."], [WHITE, YE], 70, 1420),
 (736, 830, ["THE SPRING SNAPS", "THE CIRCUIT CLOSES"], [WHITE, CY], 78, 1420),
 (831, 960, ["EVERY CLICK =", "ONE SNAP"], [WHITE, YE], 84, 1420),
 (964, 1030, ["THE WHEEL SPINS", "A SLOTTED DISC"], [WHITE, MG], 84, 1420),
 (1031, 1110, ["LIGHT BLINKS", "THROUGH THE SLOTS"], [WHITE, RD], 84, 1420),
 (1111, 1258, ["EACH BLINK =", "ONE SCROLL STEP"], [WHITE, YE], 84, 1420),
 (1266, 1340, ["HOW FAST CAN", "IT CLICK?"], [WHITE, YE], 84, 1420),
 (1561, 1640, ["REAL SPEED."], [YE], 104, 1420),
 (1641, 1735, ["NOW YOU KNOW", "HOW IT WORKS"], [WHITE, CY], 84, 1420),
 (1741, 1800, ["FOLLOW FOR MORE", "INSIDE THE OBJECT"], [WHITE, MG], 78, 1420),
]
CHAP = [(241, "CH 1 \u00b7 HOW DOES IT SEE?", CY), (601, "CH 2 \u00b7 HOW DOES IT CLICK?", RD), (961, "CH 3 \u00b7 HOW DOES IT SCROLL?", MG), (1261, "CH 4 \u00b7 HOW FAST?", YE)]
CALL = [  # f0, f1, anchor, text, colour, pill x, pill y, side
 (190, 240, "shell", "TOP SHELL", WHITE, 60, 420, "l"), (200, 240, "pcb", "CIRCUIT BOARD", MG, 60, 1050, "l"), (212, 240, "battery", "BATTERY", YE, 540, 560, "l"),
 (300, 419, "sensor", "OPTICAL SENSOR", CY, 60, 470, "l"), (420, 479, "led", "RED LED", RD, 60, 470, "l"), (480, 598, "sensor", "CAMERA CHIP", CY, 60, 470, "l"),
 (610, 719, "plunger", "BUTTON PLUNGER", RD, 60, 430, "l"), (640, 719, "leaf", "SPRING LEAF", YE, 60, 1050, "l"), (736, 960, "contact", "CONTACTS TOUCH", CY, 60, 1060, "l"), (736, 960, "leaf", "FLIPPED SPRING", YE, 60, 440, "l"),
 (975, 1260, "wheel", "SCROLL WHEEL", MG, 60, 440, "l"), (990, 1260, "disc", "SLOTTED DISC", YE, 60, 1060, "l"), (1020, 1260, "gate", "LIGHT GATE", RD, 540, 330, "l"),
]

def overlay(f):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    info = INFO.get(f, {"an": {}, "stage": 0, "steps": 0, "bp": 0, "pv": 0})
    # brand tag
    pill(d, 50, 150, "@unpausable3d", 34, MG, INK + (170,), 22)
    # chapter pill
    for c0, txt, col in CHAP:
        if c0 <= f < c0 + 110:
            t = f - c0; a = sm(t / 10) * (1 - sm((t - 98) / 10)); x = -700 + 770 * sm(t / 12)
            if t > 98: x = 70 - 900 * sm((t - 98) / 12)
            pill(d, x, 240, txt, 46, col, INK + (240,), 28)
    # captions
    for f0, f1, lines, cols, size, y in CAP:
        if f0 <= f <= f1:
            t = (f - f0) / 8; fade = 1 - sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 1800 else 1
            im = layer(("cap", f0), lines, size, cols, 12 if size >= 84 else 10)
            # backing banner for legibility
            paste_c(ov, im, W / 2, y, pop(t) if t < 1 else 1, fade)
    # callouts (lines anchored to 3D points)
    for f0, f1, key, txt, col, px, py, side in CALL:
        if f0 <= f <= f1 and key in info["an"]:
            ax, ay = info["an"][key]
            if not (40 < ax < W - 40 and 280 < ay < 1650): continue
            t = sm((f - f0) / 8); 
            box = pill(d, px, py, txt, 40, col, INK + (240,), 24)
            cx = box[2] if ax > box[2] else (box[0] if ax < box[0] else (box[0] + box[2]) / 2); cy = (box[1] + box[3]) / 2 if (ax > box[2] or ax < box[0]) else (box[3] if ay > box[3] else box[1])
            ex, ey = cx + (ax - cx) * t, cy + (ay - cy) * t
            d.line([(cx, cy), (ex, ey)], fill=col + (255,), width=7)
            if t > 0.95: d.ellipse([ax - 15, ay - 15, ax + 15, ay + 15], fill=col + (255,), outline=INK + (255,), width=4)
    # Ch1 photo counter + shutter frame
    if 300 <= f <= 598:
        n = int((f - 300) / 30 * 12000)
        pill(d, 540, 330, f"PHOTO #{n:,}", 40, CY, INK + (235,), 24)
        if ((f - 300) % 8) < 2: d.rounded_rectangle((20, 20, W - 20, H - 20), radius=40, outline=WHITE + (200,), width=10)
        # two mini frames showing the dot pattern shifting (what the chip compares)
        if f >= 480:
            for k, ox in enumerate((0, 1)):
                x0 = 70 + k * 190; y0 = 1180 if False else 560
                d.rounded_rectangle((x0, y0, x0 + 160, y0 + 160), radius=18, fill=INK + (235,), outline=(YE if k else CY) + (255,), width=5)
                for gx in range(5):
                    for gy in range(5):
                        if (gx * 7 + gy * 3 + (gx ^ gy)) % 4 == 0: 
                            xx = x0 + 18 + ((gx + ox * (1 if f > 540 else 0)) % 5) * 26; d.rectangle((xx, y0 + 18 + gy * 26, xx + 16, y0 + 34 + gy * 26), fill=(MG if k else CY) + (255,))
            d.text((70, 730), "FRAME A", font=F[34], fill=CY + (255,)); d.text((260, 730), "FRAME B", font=F[34], fill=YE + (255,))
    # CLICK big
    if 720 <= f <= 735:
        t = (f - 720) / 5; im = layer("clickbig", ["CLICK!"], 220, [YE], 18)
        paste_c(ov, im, W / 2, 560, pop(t) if t < 1 else 1 + 0.02 * math.sin(f * 2), 1 - sm((f - 731) / 4))
    if 716 <= f <= 719: paste_c(ov, layer("press", ["PRESS..."], 104, [WHITE], 12), W / 2, 560)
    # click counter (ch2)
    if 601 <= f <= 960:
        n = (f >= 720) + (f >= 866) + (f >= 909); pill(d, 560, 150, f"CLICKS: {n}", 40, RD, INK + (235,), 24)
    # steps counter (ch3)
    if 961 <= f <= 1260:
        pill(d, 560, 150, f"STEPS: {info['steps']}", 40, MG, INK + (235,), 24)
        if info["steps"] and (f - 0) in INFO and any(0 <= f - s <= 4 for s in range(975, 1255)) and False: pass
    # finale CPS meter
    if 1265 <= f <= 1560:
        seg = min(3, (f - 1265) // 75); rate = (2, 4, 8, 16)[seg]
        cl = sum(1 for i, r_ in enumerate((2, 4, 8, 16)) for k in range(int(r_ * 2.5)) if round(1265 + 75 * i + k * 30 / r_) <= f)
        t = ((f - 1265) % 75) / 6; shake = (3 * math.sin(f * 2.3) * seg) if seg > 1 else 0
        paste_c(ov, layer(("cps", rate), [f"{rate}"], 220, [YE if seg < 3 else RD], 16), 360 + shake, 1560, pop(t) if t < 1 else 1)
        d.text((560, 1500), "CLICKS", font=F[70], fill=WHITE + (255,), stroke_width=8, stroke_fill=INK + (255,)); d.text((560, 1565), "PER SECOND", font=F[56], fill=WHITE + (255,), stroke_width=7, stroke_fill=INK + (255,))
        bw = 900; x0 = 90; y0 = 1700
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + 46), radius=22, fill=INK + (230,), outline=WHITE + (255,), width=4)
        fill = bw * (seg + 1 + (f - 1265 - seg * 75) / 75) / 4 if False else bw * ((seg + 1) / 4)
        d.rounded_rectangle((x0 + 6, y0 + 6, x0 + 6 + (bw - 12) * ((seg + 1) / 4), y0 + 40), radius=18, fill=(YE if seg < 3 else RD) + (255,))
        pill(d, 560, 150, f"CLICKS: {cl}", 40, YE, INK + (235,), 24)
    return ov

def zoom_blur(im, amt, n=9):
    acc = np.zeros_like(im, dtype=np.float32); c = (W / 2, H / 2)
    for i in range(n):
        s = 1 + amt * i / (n - 1); M = np.array([[s, 0, c[0] * (1 - s)], [0, s, c[1] * (1 - s)]], dtype=np.float32)
        acc += cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)

CUTS = {600: .6, 601: 1.0, 602: .5, 960: .6, 961: 1.0, 962: .5, 1260: .6, 1261: 1.0, 1262: .5, 240: .3, 241: .4, 1560: .6, 1561: 1.0, 1562: .5, 119: 0.3, 120: .3}
def load(f):
    pad = f"{f:04d}"; subs = sorted(glob.glob(os.path.join(FR, f"b{pad}_*.jpg")))
    if subs: im = np.mean([cv2.imread(p).astype(np.float32) for p in subs], axis=0).astype(np.uint8)
    else: im = cv2.imread(os.path.join(FR, f"f{pad}.jpg"))
    if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return im

def frame(f):
    im = load(f); bp = INFO.get(f, {}).get("bp", 0)
    if f in CUTS: im = zoom_blur(im, 0.10 * CUTS[f] + 0.02)
    if 121 <= f <= 135: im = zoom_blur(im, 0.05)
    # beat pulse: tiny brightness lift
    if bp > 0.05: im = cv2.addWeighted(im, 1.0, np.full_like(im, 255), 0.05 * bp, 0)
    # vignette
    ov = overlay(f); rgba = np.array(ov)
    a = rgba[:, :, 3:4].astype(np.float32) / 255; out = im.astype(np.float32) * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a
    if f in CUTS: out = out * (1 - 0.7 * CUTS[f]) + 255 * 0.7 * CUTS[f] * (1 if f in (601, 961, 1261, 1561) else 0.6)
    if 720 <= f <= 722: out = out * (1 - 0.25) + 255 * 0.25
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    a, b, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", outp], stdin=subprocess.PIPE)
    for f in range(a, b + 1):
        p.stdin.write(frame(f).tobytes())
        if f % 100 == 0: print("post", f, flush=True)
    p.stdin.close(); p.wait(); print("done", a, b)
