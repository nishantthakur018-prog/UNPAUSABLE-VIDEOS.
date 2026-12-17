"""
S01 gaming mouse - v2 graphics layer: speed HUD + counter, framed question banners with chapter badges,
CLICK! pop, sensor snapshot panels, live counters, labels. 3D frames: 360x640 -> palette -> x3; UI drawn on a
540x960 grid with the Press Start 2P pixel font (SIL OFL) -> x2. Output 1080x1920 @30 fps straight into ffmpeg.
"""
import json, os, sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FR = os.path.join(ROOT, "RENDERS/frames_s01"); AUDIO = os.path.join(ROOT, "RENDERS/s01_mix.wav")
OUT = os.path.join(ROOT, "FINAL_VIDEOS/S01_gaming_mouse_sample_v001_1080x1920.mp4")
END = 1800
PS2P = os.path.join(ROOT, "BRAND_IDENTITY/fonts/PressStart2P.ttf")
F8, F16, F24 = (ImageFont.truetype(PS2P, s) for s in (8, 16, 24))
UW, UH = 540, 960
INK, CREAM, RED, YEL, WHITE, CYAN, BLUE, MAG = (20, 12, 30), (250, 238, 210), (214, 48, 49), (255, 214, 64), (250, 250, 250), (40, 255, 240), (40, 90, 200), (255, 70, 190)
_j = json.load(open(os.path.join(ROOT, "RENDERS/labels_s01.json"))); LAB, EX = _j["labels"], _j["extra"]
PADTEX = Image.open(os.path.join(ROOT, "TEXTURES/s01_mousepad.png")).convert("RGB")

def build_palette(n=96):
    fs = [f for f in (1, 140, 300, 420, 720, 1100, 1400, 1700) if os.path.exists(f"{FR}/f_{f:04d}.png")]
    big = np.concatenate([np.array(Image.open(f"{FR}/f_{f:04d}.png").convert("RGB")) for f in fs], 0)
    return Image.fromarray(big).quantize(n, method=Image.Quantize.MEDIANCUT)
PAL = build_palette()

SPEED = [(1, 134, "REAL SPEED", RED), (135, 240, "64x SLOWER", BLUE), (241, 600, "1000x SLOWER", BLUE),
         (601, 659, "REAL SPEED", RED), (660, 800, "256x SLOWER", BLUE), (801, 960, "REAL SPEED", RED),
         (961, 1260, "8x SLOWER", BLUE), (1261, 1800, "REAL SPEED", RED)]
# (start, end, chapter badge, title, highlight word, subline)
BAN = [
    (8, 120, None, "HOW DOES A GAMING MOUSE WORK?", "GAMING MOUSE", ""),
    (121, 240, None, "TOO FAST TO SEE", "TOO FAST", "LET'S SLOW IT DOWN 64x"),
    (241, 300, 1, "WHERE'S THE CAMERA?", "CAMERA", "UNDER EVERY GAMING MOUSE"),
    (301, 419, 1, "A TINY CAMERA UNDER IT", "CAMERA", "THE LED LIGHTS UP THE PAD"),
    (420, 539, 1, "1000s OF PHOTOS A SECOND", "1000s", "IT COMPARES EACH ONE"),
    (540, 600, 1, "THE PATTERN MOVED", "MOVED", "= YOUR CURSOR MOVES"),
    (601, 659, 2, "WHAT MAKES THE CLICK?", "CLICK", "A SWITCH UNDER EACH BUTTON"),
    (660, 719, 2, "PLUNGER PUSHES A LEAF", "LEAF", "A THIN METAL SPRING"),
    (720, 800, 2, "IT SNAPS OVER", "SNAPS", "CIRCUIT CLOSED = CLICK"),
    (801, 960, 2, "THAT SNAP IS THE SOUND", "SOUND", "AND THE FEEL OF EVERY CLICK"),
    (961, 1020, 3, "HOW DOES THE WHEEL COUNT?", "WHEEL", "A SLOTTED DISC + LIGHT"),
    (1021, 1140, 3, "EACH SLOT BREAKS THE BEAM", "BEAM", "1 BLINK = 1 STEP"),
    (1141, 1260, 3, "SPIN FASTER = MORE BLINKS", "FASTER", "THE CHIP COUNTS THEM"),
    (1261, 1335, 4, "2 CLICKS A SECOND", "2", "EVERY CLICK = A SIGNAL"),
    (1336, 1410, 4, "4 CLICKS A SECOND", "4", "SWITCH > CHIP > CABLE"),
    (1411, 1485, 4, "8 CLICKS A SECOND", "8", "THE CHIP KEEPS UP"),
    (1486, 1560, 4, "16 CLICKS A SECOND", "16", "IT REPORTS UP TO 1000x A SECOND"),
    (1561, 1700, None, "BACK TO REAL SPEED", "REAL SPEED", "ALL OF THAT IN EVERY FLICK"),
    (1740, 1800, None, "HOW DOES A GAMING MOUSE WORK?", "GAMING MOUSE", ""),
]
def pop(f, a, k=5): return max(0.0, min(1.0, (f - a) / k))

def text_w(d, s, font): return d.textlength(s, font=font)
def outlined(d, xy, s, font, fill, ol=INK, w=2):
    x, y = xy
    for dx in range(-w, w + 1):
        for dy in range(-w, w + 1):
            if dx or dy: d.text((x + dx, y + dy), s, font=font, fill=ol)
    d.text((x, y), s, font=font, fill=fill)

def wrap(s, font, d, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(d, t, font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def banner(d, f, a, chap, title, hi, sub):
    p = pop(f, a);
    if p <= 0: return
    font = F24; lines = wrap(title, F24, d, 452)
    if len(lines) > 2: font = F16; lines = wrap(title, F16, d, 452)
    lh = 30 if font == F24 else 22
    h = 24 + lh * len(lines) + (18 if sub else 0)
    y0 = int(58 - (1 - p) * 30); x0, x1 = 28, UW - 28
    d.rectangle([x0 + 4, y0 + 4, x1 + 4, y0 + h + 4], fill=INK)                      # drop shadow
    d.rectangle([x0, y0, x1, y0 + h], fill=CREAM, outline=INK, width=3)
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + h - 6], outline=RED, width=2)
    y = y0 + 14
    for ln in lines:                                     # two-tone: highlight word in red
        x = (UW - text_w(d, ln, font)) / 2
        if hi and hi in ln:
            i = ln.index(hi); pre, post = ln[:i], ln[i + len(hi):]
            d.text((x, y), pre, font=font, fill=INK); x += text_w(d, pre, font)
            d.text((x, y), hi, font=font, fill=RED); x += text_w(d, hi, font)
            d.text((x, y), post, font=font, fill=INK)
        else:
            d.text((x, y), ln, font=font, fill=INK)
        y += lh
    if sub:
        d.text(((UW - text_w(d, sub, F8)) / 2, y + 2), sub, font=F8, fill=RED)
    if chap:
        cx, cy = x0 + 2, y0 + 2
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=RED, outline=INK, width=3)
        outlined(d, (cx - 7, cy - 7), str(chap), F16, WHITE, w=1)

def hud(d, f):
    for a, b, s, col in SPEED:
        if a <= f <= b:
            w = text_w(d, s, F16) + 16
            d.rectangle([10, 12, 10 + w, 38], fill=col, outline=INK, width=2)
            outlined(d, (18, 18), s, F16, WHITE if col != YEL else INK, w=1)
    clicks = EX.get(str(f), {}).get("clicks", 0)
    lab = "CLICKS"; val = f"{clicks:04d}"
    w = text_w(d, lab, F8) + text_w(d, val, F16) + 28
    d.rectangle([UW - 10 - w, 12, UW - 10, 38], fill=(40, 30, 10), outline=YEL, width=2)
    d.text((UW - w, 22), lab, font=F8, fill=YEL)
    d.text((UW - 18 - text_w(d, val, F16), 18), val, font=F16, fill=(255, 170, 40))

def labels(d, f):
    placed = []
    for name, x, y in LAB.get(str(f), []):
        ax, ay = int(x * UW), int(y * UH)
        if not (0 <= ax < UW and 0 <= ay < UH): continue
        tw = text_w(d, name, F8) + 10
        side = -1 if ax > UW * 0.55 else 1
        lx = ax + side * 60; ly = ay - 50
        bx = lx if side > 0 else lx - tw
        bx = max(6, min(UW - tw - 6, bx)); ly = max(200, min(UH - 190, ly))
        for _ in range(12):
            if not any(bx < q[2] and bx + tw > q[0] and ly < q[3] + 4 and ly + 16 > q[1] - 4 for q in placed): break
            ly += 22
        placed.append((bx, ly, bx + tw, ly + 16))
        d.line([(ax, ay), (bx + (0 if side > 0 else tw), ly + 8)], fill=YEL, width=2)
        d.rectangle([ax - 2, ay - 2, ax + 2, ay + 2], fill=YEL)
        d.rectangle([bx, ly, bx + tw, ly + 16], fill=INK, outline=YEL, width=1)
        d.text((bx + 5, ly + 4), name, font=F8, fill=WHITE)

def snapshots(img, d, f):
    if not (420 <= f <= 600): return
    p = pop(f, 420, 8); s = 112
    a = PADTEX.crop((20, 30, 52, 62)).resize((s, s), Image.NEAREST)
    shift = 3 if f >= 480 else 0
    b = PADTEX.crop((20 + shift, 30, 52 + shift, 62)).resize((s, s), Image.NEAREST)
    y = int(UH - 330 + (1 - p) * 60)
    for i, (im, lab) in enumerate(((a, "PHOTO 1"), (b, "PHOTO 2"))):
        x = 70 + i * 230
        d.rectangle([x - 6, y - 6, x + s + 6, y + s + 6], fill=INK, outline=CYAN, width=2)
        img.paste(im, (x, y)); d.text((x, y + s + 12), lab, font=F8, fill=CYAN)
    if f >= 480:
        outlined(d, (205, y + 44), ">", F24, YEL)
        outlined(d, (138, y - 34), "MOVED 3 PX RIGHT", F8, YEL, w=1)
    n = int((f - 300) / 4) if f >= 300 else 0
    d.rectangle([UW - 170, 150, UW - 10, 172], fill=INK, outline=CYAN, width=1)
    d.text((UW - 162, 157), f"PHOTOS {n:05d}", font=F8, fill=CYAN)

def counters(d, f):
    if 300 <= f < 420:
        n = int((f - 300) / 4); d.rectangle([UW - 170, 150, UW - 10, 172], fill=INK, outline=CYAN, width=1)
        d.text((UW - 162, 157), f"PHOTOS {n:05d}", font=F8, fill=CYAN)
    if 660 <= f <= 800:
        ms = min(f, 720) - 660; ms = ms / 30 / 256 * 1000
        d.rectangle([UW - 196, 150, UW - 10, 172], fill=INK, outline=YEL, width=1)
        d.text((UW - 188, 157), f"REAL TIME {ms:4.1f} MS", font=F8, fill=YEL)
    if 1000 <= f <= 1260:
        st = EX.get(str(f), {}).get("steps", 0)
        d.rectangle([UW - 150, 150, UW - 10, 172], fill=INK, outline=CYAN, width=1)
        d.text((UW - 142, 157), f"STEPS {st:03d}", font=F8, fill=CYAN)

def click_pop(d, f):
    for a in (720,):
        if a <= f <= a + 24:
            k = f - a; s = "CLICK!"
            font = F24 if k > 2 else F16
            x, y = 300, 520 - min(k, 6) * 4
            outlined(d, (x, y), s, font, YEL, ol=RED, w=3)

def overlay(f):
    img = Image.new("RGBA", (UW, UH), (0, 0, 0, 0)); d = ImageDraw.Draw(img); d.fontmode = "1"
    hud(d, f); labels(d, f); counters(d, f)
    for a, b, chap, title, hi, sub in BAN:
        if a <= f <= b: banner(d, f, a, chap, title, hi, sub)
    rgb = Image.new("RGB", (UW, UH)); snapshots(rgb, d, f)
    click_pop(d, f)
    if f <= 120:
        t = "GENERIC MODEL - NOT A SPECIFIC BRAND"; d.text(((UW - text_w(d, t, F8)) / 2, UH - 230), t, font=F8, fill=(200, 190, 230))
    return img, rgb

def frame_rgb(f):
    src = Image.open(f"{FR}/f_{f:04d}.png").convert("RGB")
    q = np.array(src.quantize(palette=PAL, dither=Image.Dither.NONE).convert("RGB"))
    q[1::2] = (q[1::2] * 0.93).astype(np.uint8)
    base = cv2.resize(q, (1080, 1920), interpolation=cv2.INTER_NEAREST)
    ov, snap = overlay(f)
    if 420 <= f <= 600:   # paste snapshot panels (drawn into ov's area) - composite snap pixels where ov has panel frames
        ov.paste(snap.convert("RGBA"), (0, 0), Image.fromarray((np.array(snap).sum(2) > 0).astype(np.uint8) * 255))
    ovu = cv2.resize(np.array(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST)
    a = ovu[:, :, 3:4].astype(np.float32) / 255
    return (base * (1 - a) + ovu[:, :, :3] * a).astype(np.uint8)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for f in [int(x) for x in sys.argv[1].split(",")]:
            Image.fromarray(frame_rgb(f)).save(os.path.join(ROOT, f"RENDERS/s01_still_{f:04d}.png"))
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30",
                           "-i", "-", "-i", AUDIO, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(1, END + 1): ff.stdin.write(frame_rgb(f).tobytes())
    ff.stdin.close(); ff.wait(); print("wrote", OUT)
