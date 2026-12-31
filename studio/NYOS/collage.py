"""Paper-collage sample of the investigation scene, 10 s, 1280x720, all drawn in code.  collage.py <frames dir> [snapshot seconds]"""
import sys, os, math, random; from PIL import Image, ImageDraw, ImageFilter, ImageChops
from pressure2d import font
FPS, W, H = 30, 1280, 720
INK, PAPER, KRAFT, RED, YEL = (28, 30, 34), (238, 230, 212), (176, 146, 108), (192, 46, 36), (246, 196, 52)
R = random.Random(9); cl = lambda v: max(0., min(1., v)); ease = lambda v: cl(v) ** 2 * (3 - 2 * cl(v))
def grain(im, amt):
    n = Image.effect_noise(im.size, amt).convert('L'); return ImageChops.overlay(im.convert('RGB'), Image.merge('RGB', (n, n, n)))
def halftone(im, step=7):
    g = im.convert('L'); out = Image.new('RGB', im.size, (226, 219, 204)); d = ImageDraw.Draw(out); px = g.load()
    for y in range(0, im.height, step):
        for x in range((y // step % 2) * step // 2, im.width, step):
            r = (1 - px[min(x, im.width - 1), min(y, im.height - 1)] / 255) * step * .72
            if r > .6: d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    return out
def torn(w, h, col, j=9):
    im = Image.new('RGBA', (w + 40, h + 40)); d = ImageDraw.Draw(im); pts = []
    for (ax, ay), (bx, by) in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0))):
        for i in range(int(max(abs(bx - ax), abs(by - ay)) / 22)):
            u = i * 22 / max(abs(bx - ax), abs(by - ay)); pts.append((20 + ax + (bx - ax) * u + R.uniform(-j, j), 20 + ay + (by - ay) * u + R.uniform(-j, j)))
    d.polygon(pts, fill=col); a = im.getchannel('A'); g = grain(im, 22).convert('RGBA'); g.putalpha(a); return g
def card(w, h, draw, title, col=PAPER, photo=True):
    c = torn(w, h, col); d = ImageDraw.Draw(c)
    if photo:
        p = Image.new('L', (w - 40, h - 110), 210); draw(ImageDraw.Draw(p), p.width, p.height); c.paste(halftone(p), (40, 36))
    else: draw(d, w, h)
    if title: d.text((c.width / 2, h - 18), title, font=font('head.ttf', 40), fill=INK, anchor='mm')
    return c
def germ(d, w, h):
    cx, cy = w / 2, h / 2
    for i in range(12):
        a = i * math.pi / 6; x, y = cx + 95 * math.cos(a), cy + 95 * math.sin(a); d.line((cx, cy, x, y), fill=40, width=9); d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=40)
    d.ellipse((cx - 68, cy - 68, cx + 68, cy + 68), fill=95)
    for i in range(9): x, y = cx + R.uniform(-40, 40), cy + R.uniform(-40, 40); d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=40)
def weapon(d, w, h):   # a sealed canister with a warning triangle, no real weapon design
    cx = w / 2; d.rounded_rectangle((cx - 62, 30, cx + 62, h - 20), 34, fill=80); d.rectangle((cx - 22, 8, cx + 22, 34), fill=40)
    d.polygon([(cx, 85), (cx - 48, 168), (cx + 48, 168)], fill=225); d.rectangle((cx - 6, 112, cx + 6, 142), fill=30); d.ellipse((cx - 7, 148, cx + 7, 162), fill=30)
def volcano(d, w, h):
    d.polygon([(0, h), (w * .36, h * .36), (w * .64, h * .36), (w, h)], fill=70); d.ellipse((w * .36, h * .31, w * .64, h * .42), fill=30)
    for i in range(14): x, y, r = w * .5 + R.uniform(-60, 80), h * .2 + R.uniform(-45, 30), R.uniform(22, 44); d.ellipse((x - r, y - r, x + r, y + r), fill=int(R.uniform(120, 175)))
def lake(d, w, h):
    d.rectangle((0, 0, w, h), fill=(203, 190, 165))
    d.polygon([(0, 0), (w, 0), (w, h * .42), (w * .78, h * .2), (w * .55, h * .4), (w * .3, h * .14), (0, h * .38)], fill=(92, 96, 82))
    pts = [(w / 2 + (w * .42 + R.uniform(-16, 16)) * math.cos(a / 40 * 6.283), h * .66 + (h * .25 + R.uniform(-9, 9)) * math.sin(a / 40 * 6.283)) for a in range(40)]
    d.polygon(pts, fill=(146, 68, 40), outline=INK)
    for i in range(26): x, y = R.uniform(w * .2, w * .8), R.uniform(h * .52, h * .8); d.line((x, y, x + R.uniform(20, 60), y), fill=(184, 104, 62), width=4)
def bottle(d, w, h):
    cx = w / 2 + 20; d.rectangle((cx - 24, 40, cx + 24, 96), fill=(150, 196, 200), outline=INK, width=5); d.rounded_rectangle((cx - 72, 90, cx + 72, h - 80), 26, fill=(150, 196, 200), outline=INK, width=5)
    d.rectangle((cx - 66, 150, cx + 66, h - 86), fill=(88, 140, 150))
def note(d, w, h, lines):
    for i, (s, c, z) in enumerate(lines): d.text((w / 2 + 20, 60 + i * 66), s, font=font('head.ttf', z), fill=c, anchor='mm')
def stamp(s, col, size=92):
    f = font('head.ttf', size); w = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f)) + 60
    im = Image.new('RGBA', (w, size + 46)); d = ImageDraw.Draw(im); d.rounded_rectangle((5, 5, w - 6, size + 40), 14, outline=col, width=10); d.text((w / 2, size / 2 + 22), s, font=f, fill=col, anchor='mm')
    a = ImageChops.multiply(im.getchannel('A'), Image.effect_noise(im.size, 70).point(lambda v: 255 if v > 70 else 90)); im.putalpha(a); return im
BG = grain(Image.new('RGB', (2600, 1460), (44, 62, 68)), 30); bd = ImageDraw.Draw(BG)
for x in range(0, 2600, 130): bd.line((x, 0, x + R.randint(-60, 60), 1460), fill=(60, 82, 88), width=2)
for y in range(0, 1460, 130): bd.line((0, y, 2600, y + R.randint(-60, 60)), fill=(60, 82, 88), width=2)
mp = torn(1900, 1060, KRAFT, 14).rotate(-1.5, expand=True); BG.paste(mp, (330, 190), mp); bd = ImageDraw.Draw(BG)
for k in range(9):   # contour lines on the map
    bd.line([(1250 + (120 + k * 75) * math.cos(a / 60 * 6.283) * (1 + .12 * math.sin(a / 60 * 25 + k)), 720 + (80 + k * 46) * math.sin(a / 60 * 6.283)) for a in range(61)], fill=(146, 118, 84), width=3)
def title_strip():
    c = torn(760, 90, YEL, 5); d = ImageDraw.Draw(c); d.text((c.width / 2, c.height / 2), 'THE LIST OF SUSPECTS', font=font('head.ttf', 52), fill=INK, anchor='mm'); return c
# name: sprite, centre x, y, angle, appears at, slaps (no float)
ITEMS = [(title_strip(), 900, 330, -2, .25), (card(360, 400, germ, 'DISEASE?'), 640, 660, -5, .9), (stamp('NO', RED), 660, 620, 14, 1.9),
         (card(360, 400, weapon, 'WEAPON?'), 1080, 690, 3, 2.4), (stamp('NO SIGN', RED, 74), 1085, 650, -11, 3.3),
         (card(360, 400, volcano, 'VOLCANO?'), 1520, 650, -3, 3.8), (stamp('NO LAVA', RED, 74), 1520, 600, 9, 4.9),
         (card(560, 440, lambda d, w, h: None, ''), 1330, 1095, 2, 5.6), (card(330, 470, lambda d, w, h: bottle(d, w, h), 'DEEP WATER', PAPER, False), 1900, 870, -4, 6.9),
         (stamp('CO\u2082', RED, 150), 1950, 640, 10, 8.3)]
lk = Image.new('RGB', (520, 330)); lake(ImageDraw.Draw(lk), 520, 330); ITEMS[7][0].paste(grain(lk, 26), (40, 36)); ImageDraw.Draw(ITEMS[7][0]).text((300, 422), 'THE LAKE TURNED RUSTY RED', font=font('head.ttf', 34), fill=INK, anchor='mm')
CAM = [(0, 900, 560, 1.15), (.9, 700, 705, 1.3), (2.3, 800, 705, 1.3), (2.9, 1080, 715, 1.3), (3.7, 1180, 710, 1.3), (4.3, 1460, 690, 1.3), (5.3, 1440, 750, 1.3), (6.1, 1340, 1125, 1.25), (6.8, 1500, 1040, 1.25), (7.5, 1820, 900, 1.3), (8.4, 1860, 850, 1.35), (9.1, 1860, 850, 1.35), (10, 1300, 810, .61)]
CAPS = [(.3, 2.2, 'A disease? ', 'No.'), (2.4, 3.7, 'A weapon? ', 'No sign of one.'), (3.8, 5.5, 'A volcano? ', 'No lava, no ash.'), (5.6, 6.9, 'But the lake ', 'had turned red.'), (7.0, 9.2, 'The answer was ', 'in the water.')]
def camera(t):
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(CAM, CAM[1:]):
        if t <= t1: u = ease((t - t0) / (t1 - t0)); return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u
    return CAM[-1][1:]
def put(c, spr, x, y, ang, s):
    im = spr.rotate(ang, expand=True, resample=Image.BICUBIC)
    if s != 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    a = im.getchannel('A'); sh = a.point(lambda v: v * 110 // 255).filter(ImageFilter.GaussianBlur(9)); o = int(12 + 60 * (s - 1))
    c.paste((8, 10, 12), (int(x - im.width / 2) + o, int(y - im.height / 2) + o), sh); c.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), a)
def frame(t):
    c = BG.copy(); step = int(t * 8); d = ImageDraw.Draw(c)
    for i, (spr, x, y, ang, at) in enumerate(ITEMS):
        if t < at: continue
        u = cl((t - at) / .22); j = random.Random(step * 31 + i)          # stop-motion jitter at 8 steps a second
        put(c, spr, x, y - (1 - u) * 90, ang + j.uniform(-.5, .5), 1 + .35 * (1 - u) ** 2)
        if i == 8:
            for k in range(26):
                p = (t * .9 + k * .137) % 1; bx = 1920 + 50 * math.sin(k * 9.7) + 6 * math.sin(t * 6 + k); by = 1000 - p * 250; r = 5 + (k % 5) * 2
                d = ImageDraw.Draw(c); d.ellipse((bx - r, by - r, bx + r, by + r), outline=PAPER, width=4)
    d = ImageDraw.Draw(c)
    for a, b, at in (((640, 470), (1080, 500), 2.6), ((1080, 500), (1520, 460), 4.1), ((1520, 460), (1330, 895), 5.9), ((1330, 895), (1900, 650), 7.2)):
        u = ease((t - at) / .6)
        if u > 0:
            e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); d.line((a, e), fill=RED, width=7)
            for p in (a, e): d.ellipse((p[0] - 14, p[1] - 14, p[0] + 14, p[1] + 14), fill=YEL, outline=INK, width=3)
    x, y, z = camera(t); w, h = 1280 / z * (1 - .006 * t), 720 / z * (1 - .006 * t)
    out = c.transform((W, H), Image.EXTENT, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), Image.BICUBIC); d = ImageDraw.Draw(out)
    for s0, s1, a, b in CAPS:
        if s0 <= t < s1:
            f = font('head.ttf', 46 * (.82 + .18 * cl((t - s0) / .16))); x = W / 2 - (d.textlength(a, font=f) + d.textlength(b, font=f)) / 2
            for s, col in ((a, (244, 247, 250)), (b, YEL)): d.text((x, 662), s, font=f, fill=col, anchor='lm', stroke_width=6, stroke_fill=INK); x += d.textlength(s, font=f)
    return out
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 2:
        for s in sys.argv[2:]: frame(float(s)).save('%s/snap_%04.1f.png' % (OUT, float(s)))
    else:
        for i in range(10 * FPS): frame(i / FPS).save('%s/%04d.jpg' % (OUT, i), quality=93)
