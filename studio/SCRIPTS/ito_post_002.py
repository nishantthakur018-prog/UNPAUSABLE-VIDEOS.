"""
INSIDE THE OBJECT - pixel finish + labels + headline text for Ep001 preview.
Input : RENDERS/frames_v002/f_####.png (360x640 Blender renders), RENDERS/labels_v002.json, RENDERS/ito001_v002_mix.wav
Output: FINAL_VIDEOS/ITO001_controller_v002_90s_1080x1920.mp4 (frames are piped straight into ffmpeg)
Run   : python3 ito_post.py            (needs: pip install pillow numpy opencv-python; ffmpeg on PATH)
Look  : fixed limited palette (no dithering) + x3 nearest-neighbour upscale = crisp pixels.
Text  : drawn on the low-res grid without anti-aliasing, so it is pixel-style but big enough for phones.
"""
import json, os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FR = os.path.join(ROOT, "RENDERS/frames_002")
AUDIO = os.path.join(ROOT, "RENDERS/ito002_mix.wav")
OUT_MP4 = os.path.join(ROOT, "FINAL_VIDEOS/ITO002_keyboard_v001_1080x1920.mp4")
LW, LH, SCALE, END = 360, 640, 3, 2250
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_BIG, F_MED, F_SM = (ImageFont.truetype(FONT, s) for s in (19, 13, 10))
CYAN, YEL, WHITE, MAG, INK = (40, 255, 240), (255, 214, 64), (250, 250, 250), (255, 70, 190), (18, 10, 34)
_j = json.load(open(os.path.join(ROOT, "RENDERS/labels_002.json")))
labels, TRAVEL = _j["labels"], _j["extra"]

# ---- fixed palette, built once from sample frames so colours never flicker
def build_palette(n=96):
    samples = [np.array(Image.open(f"{FR}/f_{f:04d}.png").convert("RGB")) for f in (60, 200, 420, 600, 700, 1000, 1150, 1450, 1760, 2200) if os.path.exists(f"{FR}/f_{f:04d}.png")]
    big = Image.fromarray(np.concatenate(samples, 0)).quantize(n, method=Image.Quantize.MEDIANCUT)
    return big
PAL = build_palette()

# ---- headline per beat: (start, end, line1, line2, colour)
HEAD = [
    (1, 120,     "WHY DOES THIS", "KEY CLICK?", YEL),
    (121, 270,   "UNDER EVERY KEYCAP", "SITS A SWITCH", WHITE),
    (271, 345,   "LET'S ZOOM INTO", "ONE SWITCH", CYAN),
    (346, 480,   "5 PARTS IN", "EVERY KEY", CYAN),
    (481, 560,   "PART 1: THE PRESS", "KEYCAP PUSHES THE STEM", YEL),
    (561, 591,   "THE SPRING", "SQUASHES", WHITE),
    (592, 640,   "AT ~2 MM THE METAL", "LEAVES TOUCH", CYAN),
    (641, 760,   "CIRCUIT CLOSED", "= KEY PRESSED", CYAN),
    (761, 830,   "THE REST IS JUST", "TRAVEL (~4 MM TOTAL)", WHITE),
    (831, 900,   "LET GO: SPRING", "PUSHES IT BACK UP", WHITE),
    (901, 960,   "PART 2: 3 KINDS", "OF SWITCH", YEL),
    (961, 1035,  "LINEAR", "SMOOTH, NO BUMP", MAG),
    (1036, 1110, "TACTILE", "A BUMP YOU FEEL", MAG),
    (1111, 1180, "CLICKY", "A JACKET SNAPS = CLICK", MAG),
    (1181, 1260, "SAME CIRCUIT.", "DIFFERENT FEEL.", WHITE),
    (1261, 1340, "PART 3: THE MATRIX", "KEYS WIRED IN ROWS + COLUMNS", YEL),
    (1341, 1419, "THE CHIP SCANS ONE", "COLUMN AT A TIME", CYAN),
    (1420, 1540, "PRESSED KEY CONNECTS", "ITS ROW + COLUMN", CYAN),
    (1541, 1650, "A DIODE PER KEY", "STOPS 'GHOST' KEYS", WHITE),
    (1651, 1740, "PART 4: TO THE SCREEN", "CHIP SENDS A KEY CODE", YEL),
    (1741, 1870, "OVER USB", "TO THE COMPUTER", CYAN),
    (1871, 1950, "REAL SPEED:", "A FEW MILLISECONDS", YEL),
    (1951, 2130, "EVERY KEY.", "EVERY PRESS.", WHITE),
    (2131, 2250, "INSIDE THE OBJECT", "WHAT SHOULD WE OPEN NEXT?", YEL),
]
def pop(f, a, k=6):  # 0..1 pop-in
    return max(0.0, min(1.0, (f - a) / k))

def draw_text_c(d, y, txt, font, col):
    w = d.textlength(txt, font=font); x = (LW - w) / 2
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        d.text((x + dx, y + dy), txt, font=font, fill=INK)
    d.text((x, y), txt, font=font, fill=col)

def overlay(f):
    img = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(img); d.fontmode = "1"
    for a, b, l1, l2, col in HEAD:
        if a <= f <= b:
            p = pop(f, a); y0 = int(70 - (1 - p) * 20)
            if p > 0:
                draw_text_c(d, y0, l1, F_BIG if len(l1) <= 29 else F_MED, col)
                draw_text_c(d, y0 + 24, l2, F_BIG if len(l2) <= 29 else F_MED, WHITE)
    # component labels with leader lines
    placed = []
    for name, x, y in labels.get(str(f), []):
        ax, ay = int(x * LW), int(y * LH)
        if not (0 <= ax < LW and 0 <= ay < LH): continue
        tw = d.textlength(name, font=F_SM) + 8
        side = -1 if ax > LW * 0.55 else 1
        lx = ax + side * 40; ly = ay - 34
        bx = lx if side > 0 else lx - tw
        bx = max(4, min(LW - tw - 4, bx)); ly = max(130, min(LH - 140, ly))
        for _ in range(12):   # keep label boxes from covering each other
            if not any(bx < px1 and bx + tw > px0 and ly < py1 + 3 and ly + 14 > py0 - 3 for px0, py0, px1, py1 in placed): break
            ly += 19
        placed.append((bx, ly, bx + tw, ly + 14))
        d.line([(ax, ay), (lx, ly + 7)], fill=YEL, width=1)
        d.rectangle([ax - 1, ay - 1, ax + 1, ay + 1], fill=YEL)
        d.rectangle([bx, ly, bx + tw, ly + 14], fill=INK, outline=YEL)
        d.text((bx + 4, ly + 1), name, font=F_SM, fill=WHITE)
    # key travel gauge (C4): shows depth in mm and the 2 mm actuation point
    if str(f) in TRAVEL:
        mm = max(0.0, min(4.0, TRAVEL[str(f)]))
        gx0, gy0, gw, gh = 300, 190, 14, 200
        d.rectangle([gx0 - 2, gy0 - 2, gx0 + gw + 2, gy0 + gh + 2], fill=INK, outline=CYAN)
        d.rectangle([gx0, gy0, gx0 + gw, gy0 + int(gh * mm / 4.0)], fill=YEL)
        ay = gy0 + gh // 2
        d.line([(gx0 - 8, ay), (gx0 + gw + 2, ay)], fill=MAG, width=1)
        d.text((gx0 - 70, ay - 12), "CLICK", font=F_SM, fill=MAG); d.text((gx0 - 70, ay + 1), "AT 2MM", font=F_SM, fill=MAG)
        d.text((gx0 - 22, gy0 + gh + 6), f"{mm:3.1f}MM", font=F_SM, fill=WHITE)
    if f <= 120:
        t = "GENERIC MODEL - NOT A SPECIFIC BRAND"
        d.text(((LW - d.textlength(t, font=F_SM)) / 2, LH - 150), t, font=F_SM, fill=(170, 160, 200))
    return img

def frame_rgb(f):
    src = Image.open(f"{FR}/f_{f:04d}.png").convert("RGB")
    q = src.quantize(palette=PAL, dither=Image.Dither.NONE).convert("RGB")
    arr = np.array(q); arr[1::2] = (arr[1::2] * 0.92).astype(np.uint8)   # subtle scanlines
    comp = Image.alpha_composite(Image.fromarray(arr).convert("RGBA"), overlay(f)).convert("RGB")
    return cv2.resize(np.array(comp), (LW * SCALE, LH * SCALE), interpolation=cv2.INTER_NEAREST)

if __name__ == "__main__":
    import subprocess
    if len(sys.argv) > 1:   # stills for checking: python3 ito_post.py 100,500
        for f in [int(x) for x in sys.argv[1].split(",")]:
            Image.fromarray(frame_rgb(f)).save(os.path.join(ROOT, f"RENDERS/still_{f:04d}.png"))
        sys.exit()
    os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{LW*SCALE}x{LH*SCALE}", "-r", "30", "-i", "-", "-i", AUDIO,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT_MP4], stdin=subprocess.PIPE)
    for f in range(1, END + 1):
        ff.stdin.write(frame_rgb(f).tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", OUT_MP4)
