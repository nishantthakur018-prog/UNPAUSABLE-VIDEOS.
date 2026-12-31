"""One 22 s sample, four styles: dark mystery (3D still), satellite briefing, flat science cartoon, watercolour.
styles.py <hero1.png> <frames dir> [snapshot seconds]"""
import sys, os, math, random; import numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageChops
from pressure2d import font
FPS, W, H, END = 30, 1280, 720, 22.0
cl = lambda v: max(0., min(1., v)); ease = lambda v: cl(v) ** 2 * (3 - 2 * cl(v)); R = random.Random(11); RNG = np.random.default_rng(5)
def noise(w, h, cell):
    a = Image.fromarray((RNG.random((h // cell + 2, w // cell + 2)) * 255).astype('uint8')); return np.asarray(a.resize((w, h), Image.BICUBIC), float) / 255
def fbm(w, h, cell): return (noise(w, h, cell) + .5 * noise(w, h, cell // 2) + .25 * noise(w, h, cell // 4)) / 1.75
def cap(d, a, b, col, u, ink=(8, 11, 18), y=655):
    f = font('head.ttf', 44 * (.85 + .15 * cl(u / .18))); x = W / 2 - (d.textlength(a, font=f) + d.textlength(b, font=f)) / 2
    for s, c in ((a, (244, 248, 252)), (b, col)): d.text((x, y), s, font=f, fill=c, anchor='lm', stroke_width=6, stroke_fill=ink); x += d.textlength(s, font=f)
def zoom(im, z, cx=.5, cy=.5):
    w, h = im.width / z, im.height / z; x, y = (im.width - w) * cx, (im.height - h) * cy; return im.transform((W, H), Image.EXTENT, (x, y, x + w, y + h), Image.BICUBIC)
# 1 dark mystery
HERO = Image.open(sys.argv[1]).convert('RGB').resize((1600, 900), Image.LANCZOS); FOG = fbm(2600, 720, 160)
yy, xx = np.mgrid[0:H, 0:W]; VIG = np.clip(1.15 - (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.9, .25, 1)[..., None]
def mystery(t):
    a = np.asarray(zoom(HERO, 1.0 + .045 * t, .5, .55), float) * .82; o = int(t * 55)
    m = (np.clip(FOG[:, o:o + W] - .42, 0, 1) * np.clip((yy - 260) / 300, 0, 1) * 1.1)[..., None]
    a = a * (1 - m) + np.array((120, 140, 156.)) * m; im = Image.fromarray(np.clip(a * VIG, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    s = '21 AUGUST 1986  ·  ABOUT 9 PM'; n = int(cl((t - .3) / 1.4) * len(s)); d.text((70, 80), s[:n], font=font('mono.ttf', 30), fill=(255, 181, 71))
    if t > 1.6: cap(d, 'Then the lake ', 'did something.', (255, 181, 71), t - 1.6)
    return im
# 2 satellite briefing (drawn terrain, not real imagery)
def terrain():
    h = fbm(1920, 1080, 260); X, Y = np.meshgrid(np.arange(1920), np.arange(1080))
    lake = np.hypot((X - 900) / 150, (Y - 470) / 115); h += np.clip(lake - 1, 0, 2) * .10
    valleys = []
    for pts in (((900, 560), (820, 700), (880, 820), (760, 1000)), ((1030, 500), (1200, 560), (1330, 700), (1520, 760), (1700, 930))):
        m = Image.new('L', (1920, 1080), 0); ImageDraw.Draw(m).line(pts, fill=255, width=70, joint='curve'); v = np.asarray(m.filter(ImageFilter.GaussianBlur(30)), float) / 255; h -= v * .22; valleys.append(pts)
    gy, gx = np.gradient(h); shade = np.clip(.62 + (-gx - gy) * 38, .2, 1.15); t = np.clip((h - .2) / .9, 0, 1)[..., None]
    col = np.array((34, 62, 52.)) * (1 - t) + np.array((134, 112, 82.)) * t; col = col * shade[..., None] * (.9 + .2 * fbm(1920, 1080, 24)[..., None])
    w = np.clip((1.06 - lake) / .08, 0, 1)[..., None]; col = col * (1 - w) + np.array((16, 74, 104.)) * w
    return Image.fromarray(np.clip(col, 0, 255).astype('uint8')), valleys
TER, VALLEYS = terrain()
def along(pts, u):
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; s = u * sum(L); out = [pts[0]]
    for a, b, l in zip(pts, pts[1:], L):
        if s <= 0: break
        k = min(1, s / l); out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); s -= l
    return out
def satellite(t):
    im = TER.copy().convert('RGBA'); gas = Image.new('RGBA', im.size); d = ImageDraw.Draw(gas)
    for k, pts in enumerate(VALLEYS):
        p = along(pts, ease((t - 1.0 - k * .3) / 3.2))
        if len(p) > 1:
            d.line(p, fill=(255, 181, 71, 150), width=64, joint='curve')
            for i in range(60):
                q = along(pts, ((t * .22 + i / 60) % 1) * ease((t - 1.0 - k * .3) / 3.2)); x, y = q[-1]; j = random.Random(i + k * 99); r = j.uniform(8, 20); x += j.uniform(-30, 30); y += j.uniform(-30, 30); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 205, 130, 130))
    im.alpha_composite(gas.filter(ImageFilter.GaussianBlur(9))); im = zoom(im.convert('RGB'), 1.55 - .45 * ease(t / 4.5), .42, .42); d = ImageDraw.Draw(im, 'RGBA'); CY = (53, 217, 232)
    for x in range(0, W, 160): d.line((x, 0, x, H), fill=CY + (40,))
    for y in range(0, H, 120): d.line((0, y, W, y), fill=CY + (40,))
    sy = (t * 260) % H; d.rectangle((0, sy, W, sy + 3), fill=CY + (90,))
    for x, y, dx, dy in ((24, 24, 1, 1), (W - 24, 24, -1, 1), (24, H - 24, 1, -1), (W - 24, H - 24, -1, -1)): d.line((x, y + 46 * dy, x, y, x + 46 * dx, y), fill=CY, width=4)
    d.text((48, 44), 'BRIEFING  ·  6.44° N  10.30° E', font=font('mono.ttf', 26), fill=CY, stroke_width=3, stroke_fill=(8, 11, 18))
    d.text((48, 80), 'illustration, not a real satellite image', font=font('mono.ttf', 17), fill=(220, 228, 236), stroke_width=3, stroke_fill=(8, 11, 18))
    u = ease((t - .6) / .5)
    if u > 0:
        d.ellipse((520, 225, 520 + 150, 375), outline=CY + (int(255 * u),), width=3); d.line((660, 260, 760, 190, 760 + 190 * u, 190), fill=CY, width=3)
        d.text((766, 162), 'LAKE NYOS', font=font('mono.ttf', 30), fill=(244, 248, 252), stroke_width=4, stroke_fill=(8, 11, 18))
    if t > 1.6: cap(d, 'Heavy gas ', 'flowed downhill.', (255, 181, 71), t - 1.6)
    return im
# 3 flat science cartoon
MOL = [(R.uniform(120, 1160), R.uniform(330, 560), R.uniform(26, 40), R.random() * 6.28) for _ in range(22)]
def molecule(d, x, y, r, t, mood):
    O, C = (255, 112, 90), (74, 66, 110)
    for s in (-1, 1): d.ellipse((x + s * r * 1.05 - r * .66, y - r * .66, x + s * r * 1.05 + r * .66, y + r * .66), fill=O, outline=(46, 24, 84), width=4)
    d.ellipse((x - r, y - r, x + r, y + r), fill=C, outline=(46, 24, 84), width=4)
    for s in (-1, 1):
        ex = x + s * r * .36; d.ellipse((ex - r * .22, y - r * .32, ex + r * .22, y + r * .12), fill=(255, 255, 255)); d.ellipse((ex - r * .09, y - r * .17, ex + r * .09, y + r * .02), fill=(20, 14, 40))
    if mood: d.ellipse((x - r * .2, y + r * .3, x + r * .2, y + r * .68), fill=(20, 14, 40))
    else: d.arc((x - r * .35, y + r * .08, x + r * .35, y + r * .55), 20, 160, fill=(255, 255, 255), width=4)
def cartoon(t):
    im = Image.new('RGB', (W, H), (48, 24, 96)); d = ImageDraw.Draw(im)
    for i in range(40): j = random.Random(i); x, y, r = j.uniform(0, W), j.uniform(0, 190), j.uniform(1.5, 4); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 226, 150))
    for i, col in enumerate([(46, 196, 214), (32, 156, 196), (30, 116, 172), (36, 82, 146), (38, 54, 112)]):
        y0 = 200 + i * 92; d.polygon([(x, y0 + 13 * math.sin(x / 90 + t * 2.2 + i * 1.7)) for x in range(0, W + 41, 40)] + [(W, H), (0, H)], fill=col)
    d.polygon([(0, 190), (90, 230), (60, H), (0, H)], fill=(120, 74, 96)); d.polygon([(W, 190), (W - 90, 230), (W - 60, H), (W, H)], fill=(120, 74, 96))
    rise = ease((t - 3.0) / 1.8)
    for i, (x, y, r, ph) in enumerate(MOL):
        lead = i % 3 == 0; up = rise * (330 + i * 6) if lead else 0; yy_ = y + 9 * math.sin(t * 3 + ph) - up
        if lead and rise > .05: d.ellipse((x - r * 2.3, yy_ - r * 2.3, x + r * 2.3, yy_ + r * 2.3), outline=(225, 250, 255), width=6)
        molecule(d, x + 8 * math.sin(t * 2 + ph), yy_, r, t, lead and rise > .05)
    for i, ax in enumerate((250, 640, 1030)):
        u = ease((t - .5 - i * .15) / .4)
        if u > 0 and t < 3.0:
            y = 90 + 150 * u + 10 * math.sin(t * 6); d.rounded_rectangle((ax - 24, y - 110, ax + 24, y), 10, fill=(255, 210, 74), outline=(46, 24, 84), width=5); d.polygon([(ax - 56, y), (ax + 56, y), (ax, y + 60)], fill=(255, 210, 74), outline=(46, 24, 84), width=5)
    if .6 < t < 3.0: cap(d, 'Pressure ', 'holds the gas in.', (255, 210, 74), t - .6, (46, 24, 84))
    if t >= 3.0: cap(d, 'Until something ', 'lifts it.', (255, 210, 74), t - 3.0, (46, 24, 84))
    return im
# 4 watercolour
PW, PH = 1600, 900; WN = fbm(PW + 80, PH + 80, 60); PAPER = np.ones((PH, PW, 3)) * np.array((244, 238, 224.)) * (.95 + .08 * fbm(PW, PH, 6)[..., None])
def wash(base, pts, col, alpha, wobble=34, blur=2.2):
    m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).polygon(pts, fill=255); a = np.asarray(m, float) / 255
    Y, X = np.mgrid[0:PH, 0:PW]; ox = ((WN[40:40 + PH, 40:40 + PW] - .5) * wobble * 2).astype(int); oy = ((WN[0:PH, 80:80 + PW] - .5) * wobble * 2).astype(int)
    a = a[np.clip(Y + oy, 0, PH - 1), np.clip(X + ox, 0, PW - 1)]; mi = Image.fromarray((a * 255).astype('uint8'))
    soft = np.asarray(mi.filter(ImageFilter.GaussianBlur(blur)), float) / 255; edge = np.clip(soft - np.asarray(mi.filter(ImageFilter.GaussianBlur(9)), float) / 255, 0, 1)
    k = np.clip(soft * alpha * (.65 + .7 * fbm(PW, PH, 140)) + edge * .9 * alpha, 0, 1)[..., None]; return base * (1 - k * (1 - np.array(col, float) / 255))
def ridge(y, amp, seed): j = random.Random(seed); return [(-60, PH)] + [(x, y + j.uniform(-amp, amp)) for x in range(-60, PW + 200, 190)] + [(PW + 60, PH)]
def painting():
    p = PAPER.copy()
    p = wash(p, [(0, 0), (PW, 0), (PW, 380), (0, 420)], (170, 190, 210), .8, 60, 14)
    sun = [(1130 + 75 * math.cos(a / 20 * 6.28), 210 + 75 * math.sin(a / 20 * 6.28)) for a in range(20)]; p = wash(p, sun, (244, 184, 110), .95, 14)
    for y, col, al, s in ((330, (140, 156, 182), .8, 1), (430, (104, 134, 140), .85, 2), (540, (112, 140, 100), .9, 3), (680, (86, 104, 70), .95, 4)): p = wash(p, ridge(y, 60, s), col, al)
    p = wash(p, [(540, 640), (800, 600), (1060, 650), (940, 730), (650, 725)], (128, 122, 128), .9, 20)
    for x, y, s in ((300, 700, 1.0), (430, 740, 1.2), (1180, 690, .9)):
        p = wash(p, [(x - 60 * s, y), (x + 60 * s, y), (x + 60 * s, y + 70 * s), (x - 60 * s, y + 70 * s)], (226, 178, 120), 1.0, 7, 1.2)
        p = wash(p, [(x - 85 * s, y + 6), (x, y - 62 * s), (x + 85 * s, y + 6)], (196, 92, 60), 1.0, 9, 1.2)
    return Image.fromarray(np.clip(p, 0, 255).astype('uint8'))
PAINT = painting(); PAPER8 = Image.fromarray(np.clip(PAPER, 0, 255).astype('uint8')); ORDER = fbm(W, H, 190)
def watercolour(t):
    k = cl(t / 2.2) * 1.25; m = np.clip((k - (.55 * ORDER + .45 * (np.hypot(xx - W * .5, yy - H * .55) / 750))) * 7, 0, 1)
    im = Image.composite(zoom(PAINT, 1.0 + .03 * t), zoom(PAPER8, 1.0 + .03 * t), Image.fromarray((m * 255).astype('uint8'))); d = ImageDraw.Draw(im)
    if t > 1.4: cap(d, 'By morning, the valleys ', 'were silent.', (255, 196, 120), t - 1.4, (40, 40, 52))
    return im
PARTS = [(0, mystery), (5.0, satellite), (10.5, cartoon), (16.0, watercolour)]
def frame(t):
    i = max(k for k, (s, f) in enumerate(PARTS) if t >= s); s, f = PARTS[i]; u = (t - s) / .7
    if i == 0 or u >= 1: return f(t - s)
    a = PARTS[i - 1][1](t - PARTS[i - 1][0]); b = f(t - s); u = ease(u)
    if i == 1:        # pull up into the sky: the night shrinks away into the briefing
        return Image.blend(zoom(a.resize((1600, 900)), 1 + .6 * u), b, u)
    if i == 2:        # dive: round window opens on the lake
        cx, cy, r = W * .43, H * .42, 20 + 1500 * u ** 2; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        out = Image.composite(b, zoom(a.resize((1600, 900)), 1 + 1.2 * u, .42, .42), m); ImageDraw.Draw(out).ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 210, 74), width=8); return out
    edge = H + 120 - (H + 340) * u   # bubble wipe up into the painting
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.rectangle((0, edge + 60, W, max(H, edge + 61)), fill=255)
    for k in range(26): x = k * 52; r = 46 + (k * 37) % 60; d.ellipse((x - r, edge + 60 - r, x + r, edge + 60 + r), fill=255)
    return Image.composite(b, a, m)
if __name__ == '__main__':
    OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 3:
        for s in sys.argv[3:]: frame(float(s)).save('%s/snap_%04.1f.png' % (OUT, float(s)))
    else:
        for n in range(int(END * FPS)): frame(n / FPS).save('%s/%04d.jpg' % (OUT, n), quality=93)
