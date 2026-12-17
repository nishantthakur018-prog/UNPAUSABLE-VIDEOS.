import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import ito_post_cel as P
import ito_post_engine as E
import ito_map40 as M
W, H = 1080, 1920
WH, CY, MG, YE, RD, INK = E.WH, E.CY, E.MG, E.YE, E.RD, E.INK
IE, IH = M.load_info(); E.INFO = IE
E.CHAP[3] = (1201, "CH 4 \u00b7 HOW FAST?", RD)
CAPH = [(1, 47, ["WHAT'S INSIDE A", "SUPERCAR ENGINE?"], [WH, YE], 104, 400), (1, 47, ["LOOK INSIDE", "THE ENGINE"], [WH, CY], 84, 1500),
        (49, 120, ["800+ EXPLOSIONS", "EVERY SECOND"], [YE, WH], 104, 400)]
NCUTS = {120: .3, 121: 1.0, 122: .5, 480: .3, 481: 1.0, 482: .5, 610: .3, 611: 1.0, 612: .5, 730: .3, 731: 1.0, 732: .5, 1090: .3, 1091: 1.0, 1092: .5}
def hook_overlay(n):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); info = IH.get(n, {"spd": 0})
    P.pill(d, 50, 150, "@unpausable3d", 34, MG, INK + (170,), 22)
    for f0, f1, lines, cols, size, y in CAPH:
        if f0 <= n <= f1:
            t = (n - f0) / 8; fade = 1 - P.sm((n - (f1 - 6)) / 6) if n > f1 - 6 and f1 < 120 else 1
            P.paste_c(ov, P.layer(("caph", f0, y), lines, size, cols, 12 if size >= 84 else 10), W / 2, y, P.pop(t) if t < 1 else 1, fade)
    if 40 <= n <= 48: P.pill(d, 60, 560, "SCANNING ENGINE...", 40, CY, INK + (235,), 24)
    if n >= 49: P.pill(d, 60, 560, "X-RAY VIEW", 40, CY, INK + (235,), 24)
    if n >= 58:
        rpm = min(8500, info["spd"] * 283.3); P.pill(d, 640, 150, f"{int(rpm):,} RPM", 40, RD if rpm > 7500 else YE, INK + (235,), 24)
    return ov
def frame(n):
    kind, s, _ = M.MAP[n - 1]
    P.FR = M.FH if kind == "H" else M.FE
    im = P.load(s)
    if kind == "H":
        bp = IH.get(s, {}).get("bp", 0)
        if 46 <= n <= 52:
            sh = 10 if n in (48, 49, 50) else 5; im2 = im.copy(); im2[:, sh:, 2] = im[:, :-sh, 2]; im2[:, :-sh, 0] = im[:, sh:, 0]; im = im2
        if 46 <= n <= 49: im = P.zoom_blur(im, .08)
        if n >= 100 and n <= 120: im = P.zoom_blur(im, .02 + .05 * (n - 100) / 20)
        ov = hook_overlay(n)
    else:
        bp = IE.get(s, {}).get("bp", 0); ov = E.overlay(s)
    c = NCUTS.get(n, 0)
    if c: im = P.zoom_blur(im, 0.10 * c + 0.02)
    if bp > 0.05: im = cv2.addWeighted(im, 1.0, np.full_like(im, 255), 0.05 * bp, 0)
    rgba = np.array(ov); a = rgba[:, :, 3:4].astype(np.float32) / 255
    out = im.astype(np.float32) * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a
    if c: out = out * (1 - 0.7 * c) + 255 * 0.7 * c * (1 if n in (121, 481, 611, 731, 1091) else 0.6)
    fl = {48: .85, 49: .55, 50: .25}.get(n, 0); out = out * (1 - fl) + 255 * fl
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    a, b, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    for n in range(a, b + 1): pr.stdin.write(frame(n).tobytes())
    pr.stdin.close(); pr.wait(); print("done", a, b)
