import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
W, H = 1080, 1920
FR = os.path.join(P.ROOT, "RENDERS/frames_pause")
CAP = [(1, 120, ["CAN YOU PAUSE IT", "AT THE PERFECT MOMENT?"], [P.WHITE, P.YE], 78, 400), (1, 120, ["WHEN THE BALLOON", "TOUCHES THE RING"], [P.WHITE, P.CY], 70, 1560),
       (121, 260, ["KEEP WATCHING..."], [P.WHITE], 84, 1560), (261, 372, ["GET READY..."], [P.YE], 104, 1560),
       (381, 450, ["MISSED IT?", "WATCH AGAIN"], [P.WHITE, P.YE], 104, 1480), (451, 600, ["COMMENT YOUR", "SCREENSHOT"], [P.WHITE, P.MG], 104, 1450)]
def overlay(f):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    P.pill(d, 50, 150, "@unpausable3d", 34, P.MG, P.INK + (170,), 22)
    if 121 <= f <= 372: P.pill(d, 90, 300, "PAUSE WHEN IT TOUCHES THE RING", 40, P.CY, P.INK + (235,), 24)
    for f0, f1, lines, cols, size, y in CAP:
        if f0 <= f <= f1:
            t = (f - f0) / 8; fade = 1 - P.sm((f - (f1 - 6)) / 6) if f > f1 - 6 and f1 < 600 else 1
            P.paste_c(ov, P.layer(("pcap", f0, y), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, P.pop(t) if t < 1 else 1, fade)
    if 361 <= f <= 364: d.text((690, 560), "YOU GOT IT", font=P.F[34], fill=P.YE + (255,), stroke_width=4, stroke_fill=P.INK + (255,))
    if 373 <= f <= 400:
        t = (f - 373) / 6; P.paste_c(ov, P.layer("pop", ["POP!"], 220, [P.YE], 18), W / 2, 700, P.pop(t) if t < 1 else 1, 1 - P.sm((f - 392) / 8))
    return ov
def frame(f):
    im = cv2.imread(os.path.join(FR, f"f{f:04d}.jpg")); 
    if im.shape[1] != W: im = cv2.resize(im, (W, H))
    rgba = np.array(overlay(f)); a = rgba[:, :, 3:4].astype(np.float32) / 255
    out = im.astype(np.float32) * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a
    fl = {373: .85, 374: .55, 375: .25}.get(f, 0); out = out * (1 - fl) + 255 * fl
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", sys.argv[1]], stdin=subprocess.PIPE)
    for f in range(1, 601): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); print("done")
