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
FR = os.path.join(ROOT, "RENDERS/frames_v002")
AUDIO = os.path.join(ROOT, "RENDERS/ito001_v002_mix.wav")
OUT_MP4 = os.path.join(ROOT, "FINAL_VIDEOS/ITO001_controller_v002_90s_1080x1920.mp4")
LW, LH, SCALE, END = 360, 640, 3, 2160
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_BIG, F_MED, F_SM = (ImageFont.truetype(FONT, s) for s in (19, 13, 10))
CYAN, YEL, WHITE, MAG, INK = (40, 255, 240), (255, 214, 64), (250, 250, 250), (255, 70, 190), (18, 10, 34)
_j = json.load(open(os.path.join(ROOT, "RENDERS/labels_v002.json")))
labels, STICK = _j["labels"], _j["stick"]

# ---- fixed palette, built once from sample frames so colours never flicker
def build_palette(n=96):
    samples = [np.array(Image.open(f"{FR}/f_{f:04d}.png").convert("RGB")) for f in (1, 250, 520, 800, 1030, 1380, 1470, 1660, 1790, 2140) if os.path.exists(f"{FR}/f_{f:04d}.png")]
    big = Image.fromarray(np.concatenate(samples, 0)).quantize(n, method=Image.Quantize.MEDIANCUT)
    return big
PAL = build_palette()

# ---- headline per beat: (start, end, line1, line2, colour)
HEAD = [
    (1, 96,      "WHAT HAPPENS WHEN", "YOU PRESS A?", YEL),
    (97, 216,    "LET'S OPEN", "IT UP", WHITE),
    (217, 384,   "6 PARTS DO", "ALL THE WORK", CYAN),
    (385, 449,   "PART 1: THE BUTTON", "CAP + RUBBER DOME", YEL),
    (450, 499,   "THE CAP PUSHES", "THE RUBBER DOME DOWN", WHITE),
    (500, 539,   "CARBON PILL TOUCHES", "THE COPPER PADS", CYAN),
    (540, 579,   "CIRCUIT CLOSED", "= 'A' IS ON", CYAN),
    (580, 630,   "LET GO: DOME SPRINGS", "BACK = 'A' IS OFF", WHITE),
    (631, 672,   "NO CLICKY SWITCH,", "JUST RUBBER + CARBON", YEL),
    (673, 735,   "PART 2: THE CHIP", "MICROCONTROLLER = BRAIN", CYAN),
    (736, 830,   "IT CHECKS EVERY BUTTON", "AND STICK, NONSTOP", WHITE),
    (831, 960,   "HUNDREDS OF TIMES", "EVERY SECOND", YEL),
    (961, 1024,  "PART 3: THE STICKS", "2 SENSORS PER STICK", YEL),
    (1025, 1115, "LEFT / RIGHT TURNS", "THE X POTENTIOMETER", CYAN),
    (1116, 1205, "UP / DOWN TURNS", "THE Y POTENTIOMETER", CYAN),
    (1206, 1245, "RESISTANCE CHANGES >", "CHIP READS POSITION", WHITE),
    (1246, 1296, "WORN POTENTIOMETER", "= STICK DRIFT", MAG),
    (1297, 1360, "PART 4: RUMBLE", "MOTOR + OFF-CENTRE WEIGHT", MAG),
    (1361, 1419, "HEAVY WEIGHT", "= DEEP, SLOW RUMBLE", MAG),
    (1420, 1500, "LIGHT WEIGHT", "= FAST, SHARP BUZZ", MAG),
    (1501, 1584, "UNBALANCED SPIN", "SHAKES YOUR HANDS", WHITE),
    (1585, 1728, "PART 5: POWER", "LI-ION BATTERY FEEDS IT ALL", YEL),
    (1729, 1771, "PART 6: THE SIGNAL", "PRESS A...", CYAN),
    (1772, 1799, "PADS CLOSE >", "SIGNAL RUNS TO CHIP", CYAN),
    (1800, 1829, "CHIP PACKS 'A = ON'", "INTO A DATA PACKET", WHITE),
    (1830, 1889, "RADIO / USB SENDS IT", "TO THE CONSOLE", CYAN),
    (1890, 1989, "REAL SPEED:", "A FEW MILLISECONDS", YEL),
    (1990, 2100, "EVERY PRESS.", "EVERY TIME.", WHITE),
    (2101, 2160, "INSIDE THE OBJECT", "WHAT SHOULD WE OPEN NEXT?", YEL),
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
    # live stick read-out (chip's view of the stick)
    if str(f) in STICK and f >= 1000:
        rx, ry = STICK[str(f)]
        xv = int(max(0, min(255, round(128 + ry / 22 * 127)))); yv = int(max(0, min(255, round(128 - rx / 22 * 127))))
        bx0, by0 = 70, 455
        d.rectangle([bx0, by0, LW - 70, by0 + 52], fill=INK, outline=CYAN)
        d.text((bx0 + 8, by0 + 4), "CHIP READS:", font=F_SM, fill=CYAN)
        for k, (nm, v) in enumerate((("X", xv), ("Y", yv))):
            yy = by0 + 20 + k * 15
            d.text((bx0 + 8, yy), f"{nm} {v:3d}", font=F_SM, fill=WHITE)
            d.rectangle([bx0 + 60, yy + 2, LW - 80, yy + 10], outline=(90, 80, 130))
            d.rectangle([bx0 + 60, yy + 2, bx0 + 60 + int((LW - 140 - 60) * v / 255), yy + 10], fill=YEL)
    if f <= 96:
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
                           "-s", f"{LW*SCALE}x{LH*SCALE}", "-r", "24", "-i", "-", "-i", AUDIO,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT_MP4], stdin=subprocess.PIPE)
    for f in range(1, END + 1):
        ff.stdin.write(frame_rgb(f).tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", OUT_MP4)
