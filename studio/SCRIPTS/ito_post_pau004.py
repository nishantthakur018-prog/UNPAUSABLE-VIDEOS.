"""PAU004 Christmas tree lights: HUD / counter / captions over the Three.js frames. usage: python3 ito_post_pau003.py OUT.mp4"""
import sys, os, json, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
W, H = 1080, 1920
FR = os.path.join(P.ROOT, "RENDERS/frames_pau004")
INFO = {}
for p in glob.glob(os.path.join(FR, "an_*.json")): INFO.update({int(k): v for k, v in json.load(open(p)).items()})
CAP = [(1, 120, ["CAN YOU PAUSE IT", "WHEN ALL 24 LIGHTS ARE ON?"], [P.WHITE, P.YE], 70, 300),
       (121, 260, ["KEEP WATCHING..."], [P.WHITE], 78, 330), (261, 372, ["GET READY..."], [P.YE], 84, 330),
       (381, 450, ["MISSED IT?", "WATCH AGAIN"], [P.WHITE, P.YE], 104, 1480), (451, 600, ["COMMENT YOUR", "SCREENSHOT"], [P.WHITE, P.MG], 104, 1450)]
def overlay(f):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    P.pill(d, 50, 150, "@unpausable3d", 34, P.MG, P.INK + (170,), 22)
    if 121 <= f <= 372: P.pill(d, 170, 200, "PAUSE AT 24/24 LIGHTS ON", 40, P.CY, P.INK + (235,), 24)
    inf = INFO[f]; n = inf["p"]
    if f < 373:
        over = f >= 365
        col = P.RD if over else (P.YE if n == 24 else P.WHITE)
        P.paste_c(ov, P.layer(("cnt", n, over), [f"{n}/24"], 150, [col], 12), 540, 1545, 1.08 if n == 24 and not over else 1.0)
        lab = ("TOO MUCH POWER!" if over else ("ALL ON!" if n == 24 else "LIGHTS ON"))
        P.paste_c(ov, P.layer(("lab", lab), [lab], 46, [P.RD if over else P.CY], 8), 540, 1660)
    if 361 <= f <= 364:
        sx, sy = inf["an"]["star"]; d.text((sx + 70, sy - 10), "YOU GOT IT", font=P.F[34], fill=P.YE + (255,), stroke_width=4, stroke_fill=P.INK + (255,))
    for f0, f1, lines, cols, size, y in CAP:
        if f0 <= f <= f1:
            t = (f - f0) / 8; fade = 1 - P.sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 600 else 1
            P.paste_c(ov, P.layer(("pcap", f0, y), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, P.pop(t) if t < 1 else 1, fade)
    if 373 <= f <= 440:
        t = (f - 373) / 6; P.paste_c(ov, P.layer("pop", ["MERRY CHRISTMAS!"], 104, [P.RD], 18), W / 2, 1150, P.pop(t) if t < 1 else 1, 1 - P.sm((f - 430) / 10))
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
