"""PAU003 loading bar: HUD / counter / captions over the Three.js frames. usage: python3 ito_post_pau003.py OUT.mp4"""
import sys, os, json, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
W, H = 1080, 1920
FR = os.path.join(P.ROOT, "RENDERS/frames_pau003")
INFO = {}
for p in glob.glob(os.path.join(FR, "an_*.json")): INFO.update({int(k): v for k, v in json.load(open(p)).items()})
CAP = [(1, 120, ["CAN YOU PAUSE IT", "AT THE PERFECT MOMENT?"], [P.WHITE, P.YE], 78, 400), (1, 120, ["WHEN IT HITS", "EXACTLY 100%"], [P.WHITE, P.CY], 84, 1560),
       (121, 260, ["KEEP WATCHING..."], [P.WHITE], 84, 1560), (261, 372, ["GET READY..."], [P.YE], 104, 1560),
       (381, 450, ["MISSED IT?", "WATCH AGAIN"], [P.WHITE, P.YE], 104, 1480), (451, 600, ["COMMENT YOUR", "SCREENSHOT"], [P.WHITE, P.MG], 104, 1450)]
def overlay(f):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    P.pill(d, 50, 150, "@unpausable3d", 34, P.MG, P.INK + (170,), 22)
    if 121 <= f <= 372: P.pill(d, 140, 300, "PAUSE AT EXACTLY 100%", 40, P.CY, P.INK + (235,), 24)
    inf = INFO[f]; pc = inf["p"]; cx, cy = inf["an"]["cnt"]; lx, ly = inf["an"]["lab"]
    if f < 373:
        col = P.YE if pc == 100 else (P.RD if pc > 100 else P.WHITE)
        P.paste_c(ov, P.layer(("cnt", pc), [f"{pc}%"], 150, [col], 12), cx, cy, 1.08 if pc == 100 else 1.0)
        lab = "LOADING" + "." * (1 + (f // 10) % 3) if pc < 100 else ("COMPLETE!" if pc == 100 else "WAIT... WHAT?")
        P.paste_c(ov, P.layer(("lab", lab), [lab], 46, [P.CY if pc <= 100 else P.RD], 8), lx, ly)
    if 361 <= f <= 364:
        ex, ey = inf["an"]["end"]; d.text((ex - 250, ey + 70), "YOU GOT IT", font=P.F[34], fill=P.YE + (255,), stroke_width=4, stroke_fill=P.INK + (255,))
    for f0, f1, lines, cols, size, y in CAP:
        if f0 <= f <= f1:
            t = (f - f0) / 8; fade = 1 - P.sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 600 else 1
            P.paste_c(ov, P.layer(("pcap", f0, y), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, P.pop(t) if t < 1 else 1, fade)
    if 373 <= f <= 402:
        t = (f - 373) / 6; P.paste_c(ov, P.layer("pop", ["OVERLOAD!"], 150, [P.RD], 18), W / 2, 760, P.pop(t) if t < 1 else 1, 1 - P.sm((f - 394) / 8))
    return ov
def frame(f):
    im = cv2.imread(os.path.join(FR, f"f{f:04d}.jpg"))
    if im.shape[1] != W: im = cv2.resize(im, (W, H))
    rgba = np.array(overlay(f)); a = rgba[:, :, 3:4].astype(np.float32) / 255
    out = im.astype(np.float32) * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a
    fl = {373: .85, 374: .55, 375: .25}.get(f, 0); out = out * (1 - fl) + 255 * fl
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", sys.argv[1]], stdin=subprocess.PIPE)
    for f in range(1, 601): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); print("done")
