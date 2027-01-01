"""The scenes of the Lake Nyos film. Each scene(t, D, **kw) returns an image; t = seconds since it began, D = its length."""
import os, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit2d import *

PLATES = os.environ.get('PLATES', 'plates')


# ---------------------------------------------------------------- 3D plates
_C = {}


def load(path):
    if path not in _C:
        if len(_C) > 40: _C.clear()
        _C[path] = Image.open(path).convert('RGB')
    return _C[path]


def cover(im, z, cx=.5, cy=.5):
    w, h = im.width / z, im.height / z
    x, y = (im.width - w) * cx, (im.height - h) * cy
    return im.transform((W, H), Image.EXTENT, (x, y, x + w, y + h), Image.BICUBIC)


def bulge(t, D, a=0, b=74, hold=0, text=None, date=False, z0=1.08, z1=1.0):
    u = cl(t / max(.1, D - hold))
    x = a + (b - a) * u; i = int(x); j = min(74, i + 1)
    im = load('%s/bulge/%03d.png' % (PLATES, i))
    if x - i > .01: im = Image.blend(im, load('%s/bulge/%03d.png' % (PLATES, j)), x - i)
    out = cover(im, z0 + (z1 - z0) * cl(t / D), .5, .55)
    p = Pen(out)
    dust(p, t, ICE, 50, 60, 6)
    if text: p.pop(640, 110, text, 44, AMB, t, .4)
    if date:
        s = '21 AUGUST 1986  ·  CAMEROON'; n = int(cl((t - .2) / 1.2) * len(s))
        p.mono(70, 80, s[:n], 30, AMB, 'lm')
    return out


def plate(t, D, n=4, z0=1.0, z1=1.14, cx=.5, cy=.5, cx1=None, label=None, sub=None, spray=False):
    u = ease(t / D)
    out = cover(load('%s/hero%d.png' % (PLATES, n)), z0 + (z1 - z0) * u, cx + ((cx1 if cx1 is not None else cx) - cx) * u, cy)
    p = Pen(out)
    if spray:   # falling droplets around the fountain
        for i in range(260):
            x, y, q, r = DOTS[i]
            k = (t * (.5 + q * .5) + y) % 1
            p.circ(640 + (x - .5) * 420 * k, 190 + 430 * k * k, 1.5 + 2.5 * r, fill=(237, 244, 250, int(200 * (1 - k))))
    dust(p, t, ICE, 40, 50)
    if label: p.rect(270, 54, 1010, 170 if sub else 126, fill=(5, 10, 20, int(190 * cl((t - .5) * 4))), r=18); p.pop(640, 90, label, 46, ICE, t, .5)
    if sub: p.pop(640, 142, sub, 26, CY, t, 1.2, 'mono.ttf')
    return out


# ---------------------------------------------------------------- maps
T = json.load(open(HERE + '/data/countries-50m.json'))
sx, sy = T['transform']['scale']; tx, ty = T['transform']['translate']
ARCS = []
for a_ in T['arcs']:
    x = y = 0; pts = []
    for dx, dy in a_: x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
    ARCS.append(pts)


def ring(r):
    out = []
    for i in r: out += ARCS[i] if i >= 0 else ARCS[~i][::-1]
    return out


CTRY = []
for g in T['objects']['countries']['geometries']:
    polys = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
    for pl in polys:
        r = ring(pl[0]); xs = [v[0] for v in r]; ys = [v[1] for v in r]
        if max(xs) > -40 and min(xs) < 70 and max(ys) > -40 and min(ys) < 45 and max(xs) - min(xs) < 180:
            CTRY.append((g['properties']['name'], r, (min(xs), max(xs), min(ys), max(ys))))
NYOS, MONOUN, KIVU = (10.30, 6.44), (10.59, 5.58), (29.2, -2.0)
PLACES = {'LAKE NYOS': NYOS, 'LAKE MONOUN': MONOUN, 'LAKE KIVU': KIVU}


def map_(t, D, path=((18, 3, 8.2), (12, 6, 45), (10.6, 6.2, 190)), hi=('Cameroon',), pins=('LAKE NYOS',), link=None, card=None, pop=False):
    u = cl(t / (D * .8)); n = len(path) - 1
    i = min(int(u * n), n - 1); v = ease(u * n - i); (a0, b0, k0), (a1, b1, k1) = path[i], path[i + 1]
    lon, lat = a0 + (a1 - a0) * v, b0 + (b1 - b0) * v; k = k0 * (k1 / k0) ** v * (1 + .006 * t)
    im = bg((9, 25, 42), (5, 13, 24)); p = Pen(im)
    P = lambda q: ((q[0] - lon) * k + 640, -(q[1] - lat) * k + 360)
    for g in range(-40, 80, 10 if k < 30 else 2):
        p.line([P((g, -45)), P((g, 45))], (53, 217, 232, 24), 1); p.line([P((-45, g)), P((75, g))], (53, 217, 232, 24), 1)
    for name, r, (x0, x1, y0, y1) in CTRY:
        if P((x1, 0))[0] < -50 or P((x0, 0))[0] > 1330 or P((0, y0))[1] < -50 or P((0, y1))[1] > 770: continue
        c = name in hi
        p.poly([P(q) for q in r], fill=(30, 74, 84) if c else (20, 38, 56), outline=CY if c else (70, 100, 128), width=3 if c else 1)
    for name in hi:
        q = {'Cameroon': (13.0, 4.6), 'Rwanda': (29.9, -2.0), 'Dem. Rep. Congo': (27.3, -1.5)}.get(name)
        if q and k > 14: p.mono(*P(q), name.upper().replace('DEM. REP. CONGO', 'D.R. CONGO'), 26, CY)
    if k < 14: p.mono(*P((24, 17)), 'AFRICA', 36, ICE)
    if link:
        w = ease((t - 1.2) / 1.5); a, b = PLACES[link[0]], PLACES[link[1]]
        p.line([P(a), P((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))], AMB, 5)
        if w >= 1: p.text(*P(((a[0] + b[0]) / 2 + .35, (a[1] + b[1]) / 2)), 'about 100 km', 30, AMB, anchor='lm')
    for j, name in enumerate(pins):
        at = .6 + .9 * j
        if t < at or (k < 25 and name != 'LAKE KIVU'): continue
        q = cl((t - at) / .4); x, y = P(PLACES[name]); y -= (1 - q * q) * 240
        p.poly([(x, y), (x - 15, y - 32), (x + 15, y - 32)], fill=RED); p.circ(x, y - 39, 20, fill=RED); p.circ(x, y - 39, 7, fill=ICE)
        if q >= 1:
            for m in range(3):
                rr = ((t * .8 + m / 3) % 1) * 70; p.circ(x, y, rr, outline=RED + (int(220 * (1 - rr / 70)),), width=3, ry=rr * .45)
            p.mono(x + 30, y - 42, name, 30, ICE, 'lm')
    if pop:     # people living around Kivu
        x, y = P(KIVU); lake = [(29.02, -1.6), (29.25, -1.68), (29.22, -2.0), (29.1, -2.35), (28.9, -2.45), (28.85, -2.2), (28.95, -1.9)]
        p.poly([P(q) for q in lake], fill=(32, 120, 150), outline=CY)
        for i in range(int(420 * ease((t - 1.0) / 3))):
            a, b, q, r = DOTS[i]; ang = a * 6.283; rad = .42 + .5 * b
            p.circ(*P((KIVU[0] + rad * .7 * math.cos(ang), KIVU[1] + rad * math.sin(ang))), 2.4, fill=AMB + (210,))
    if card: p.rect(440, 46, 840, 116, fill=(8, 11, 18, 225), outline=AMB, r=12); p.pop(640, 82, card, 36, AMB, t, .3, 'mono.ttf')
    return im


# ---------------------------------------------------------------- landscape (no people)
def ridge(y, amp, seed, phase=0):
    return [(-200, 900)] + [(x, y + amp * math.sin(x * .006 + seed) + amp * .5 * math.sin(x * .017 + seed * 3)) for x in range(-200, 1481, 40)] + [(1480, 900)]


def valley(t, D, sky='dusk', lamps=True, cloud=0.0, cloud0=None, cattle=False, clock=None, title=None, sound=False, birds=False, houses=True, red=False):
    u = t / D
    S = {'dusk': ((38, 42, 92), (222, 128, 88), (64, 74, 98), (34, 58, 56), (22, 40, 36)),
         'night': ((5, 10, 26), (24, 46, 76), (24, 36, 60), (12, 28, 36), (6, 16, 22)),
         'dawn': ((120, 150, 180), (236, 206, 170), (128, 148, 160), (86, 112, 90), (60, 84, 62))}[sky]
    im = bg(S[0], S[1]); p = Pen(im, 1.02 + .07 * u, 640 + 26 * u, 370)
    if sky == 'night':
        for i in range(140): x, y, q, r = DOTS[i]; p.circ(x * 1400 - 60, y * 330, .8 + r, fill=(237, 244, 250, int(90 + 120 * abs(math.sin(t + i)))))
        p.circ(1040, 110, 34, fill=(214, 228, 244)); p.circ(1056, 102, 32, fill=S[0])
    else:
        sy = 330 - (60 * u if sky == 'dawn' else -90 * u)
        p.circ(960, sy, 52, fill=(255, 214, 140))
    p.poly(ridge(330, 46, 1), fill=S[2]); p.poly(ridge(430, 40, 2.4), fill=S[3])
    # the crater lake up on the ridge
    p.circ(330, 372, 150, fill=S[2], ry=44); p.circ(330, 366, 128, fill=(150, 66, 42) if red else (28, 92, 112), ry=26)
    p.poly(ridge(545, 30, 4.2), fill=S[4])
    if houses:
        for i, (hx, hy, s) in enumerate(((560, 548, 1.0), (690, 586, 1.25), (840, 556, .9), (980, 600, 1.35), (1110, 566, .8), (420, 600, 1.1))):
            p.rect(hx - 34 * s, hy, hx + 34 * s, hy + 40 * s, fill=(126, 92, 66))
            p.poly([(hx - 46 * s, hy + 2), (hx, hy - 34 * s), (hx + 46 * s, hy + 2)], fill=(86, 52, 42))
            lit = lamps if isinstance(lamps, bool) else t < lamps + i * .7
            p.rect(hx - 9 * s, hy + 12 * s, hx + 9 * s, hy + 30 * s, fill=AMB if lit and sky != 'dawn' else (30, 24, 26))
    if cattle:
        for i, (hx, hy) in enumerate(((230, 640), (330, 668), (760, 668), (1180, 650))):
            b = 3 * math.sin(t * 1.4 + i)
            p.circ(hx, hy, 34, fill=(20, 20, 24), ry=18); p.circ(hx + 34, hy - 10 + b, 13, fill=(20, 20, 24))
            for dx in (-22, -8, 10, 22): p.line([(hx + dx, hy + 10), (hx + dx, hy + 34)], (20, 20, 24), 5)
    if birds:
        for i in range(7):
            x = (200 + i * 70 + t * 60) % 1400 - 60; y = 170 + 30 * math.sin(i * 2.1); f = 9 * math.sin(t * 7 + i)
            p.line([(x - 14, y - f), (x, y), (x + 14, y - f)], (20, 24, 34), 3)
    if sound:
        for i in range(4):
            r = ((t * .7 + i / 4) % 1) * 320; p.circ(330, 366, r, outline=AMB + (int(200 * (1 - r / 320)),), width=4, ry=r * .4)
    if cloud or cloud0 is not None:
        c = cloud if cloud0 is None else cloud0 + (cloud - cloud0) * ease(u * 1.15)
        layer = Image.new('RGBA', (W, H)); q = Pen(layer, p.z, p.cx, p.cy)
        path = [(330, 366), (420, 430), (500, 540), (640, 610), (840, 630), (1060, 650), (1320, 660)]
        L = len(path) - 1
        for i in range(int(620 * c)):
            a, b, m, r = DOTS[i]
            s = (a * c + t * .03) % max(c, .01) * L; j = min(L - 1, int(s)); f = s - j
            x = path[j][0] + (path[j + 1][0] - path[j][0]) * f + (b - .5) * (60 + 40 * s)
            y = path[j][1] + (path[j + 1][1] - path[j][1]) * f + (m - .5) * 46 + 4 * math.sin(t * 2 + i)
            q.circ(x, y, 14 + r * 30, fill=(214, 232, 240, 42))
        im.paste(layer, (0, 0), layer.filter(ImageFilter.GaussianBlur(5 * K)))
    if clock:
        p = Pen(im); p.circ(130, 130, 66, fill=(8, 11, 18, 220), outline=ICE, width=4)
        for k in range(12): a = k * math.pi / 6; p.line([(130 + 52 * math.sin(a), 130 - 52 * math.cos(a)), (130 + 60 * math.sin(a), 130 - 60 * math.cos(a))], ICE, 3)
        h = -math.pi / 2 - .06 * (1 - ease(u * 2))
        p.line([(130, 130), (130 + 32 * math.sin(h), 130 - 32 * math.cos(h))], AMB, 7); p.line([(130, 130), (130, 82)], ICE, 4)
        p.mono(130, 226, clock, 24, AMB)
    if title: Pen(im).pop(640, 110, title, 48, ICE, t, .5)
    return im


def lamp(t, D, out_at=.55, label=None, hours=False):
    u = t / D; die = ease((u - out_at) / .2); flame = 1 - die
    im = bg((10, 12, 24), (4, 5, 10))
    glow(im, 640, 300, 420, (120, 74, 30), flame * (.85 + .15 * math.sin(t * 9)))
    p = Pen(im, 1 + .08 * u, 640, 370)
    p.rect(300, 590, 980, 640, fill=(52, 34, 26), r=6)
    p.circ(640, 540, 110, fill=(150, 112, 52), ry=52); p.rect(606, 450, 674, 520, fill=(174, 132, 62), r=8)
    p.poly([(590, 455), (570, 330), (604, 180), (676, 180), (710, 330), (690, 455)], fill=(180, 220, 230, 34), outline=(200, 232, 240, 150), width=3)
    if flame > .02:
        h = 130 * flame * (1 + .07 * math.sin(t * 13)); x = 640 + 6 * math.sin(t * 8)
        p.poly([(640 - 26 * flame, 430), (640 - 16 * flame, 430 - h * .5), (x, 430 - h), (640 + 16 * flame, 430 - h * .5), (640 + 26 * flame, 430), (640, 446)], fill=(255, 160, 40, 240))
        p.circ(640, 418, 12 * flame, fill=(255, 240, 190), ry=22 * flame)
    else:
        for i in range(26):
            k = ((t - (out_at + .2) * D) * .22 + i / 26) % 1
            p.circ(640 + 30 * math.sin(k * 9 + i * .2) * k, 420 - 320 * k, 3 + 11 * k, fill=(190, 200, 214, int(60 * (1 - k))))
    if hours:
        k = ease((u - .25) / .45); p.mono(1010, 260, '+%d HOURS' % int(6 + 30 * k), 44, AMB); p.mono(1010, 312, '6 to 36 hours later', 20, ICE)
    if label: p.pop(640, 90, label, 40, ICE, t, .4)
    dust(p, t, AMB, 30, 40, 5)
    return im


# ---------------------------------------------------------------- suspects and evidence
def suspects(t, D, show=1, stamp=None, stamp_at=None, focus=0):
    im = bg((26, 40, 48), (10, 18, 26)); u = t / D
    xs = (260, 640, 1020); cx = 640 + (xs[focus] - 640) * ease(t / 1.0) * .8
    p = Pen(im, 1.0 + .28 * ease(t / 1.0), cx, 380)
    for x in range(-200, 1500, 90): p.line([(x, -40), (x + 20, 760)], (70, 96, 104, 50), 1)
    for y in range(-40, 800, 90): p.line([(-200, y), (1500, y + 16)], (70, 96, 104, 50), 1)
    for i, name in enumerate(('DISEASE?', 'WEAPON?', 'VOLCANO?')):
        x, y = xs[i], 380 + 8 * math.sin(t * 1.3 + i)
        p.rect(x - 152, y - 188, x + 168, y + 212, fill=(0, 0, 0, 90), r=8); p.rect(x - 160, y - 200, x + 160, y + 200, fill=(238, 230, 212), r=8)
        p.rect(x - 138, y - 176, x + 138, y + 116, fill=(196, 188, 170))
        ink = (38, 40, 46)
        if i == 0:
            for k in range(12): a = k * math.pi / 6 + t * .2; p.line([(x, y - 30), (x + 96 * math.cos(a), y - 30 + 96 * math.sin(a))], ink, 8); p.circ(x + 96 * math.cos(a), y - 30 + 96 * math.sin(a), 14, fill=ink)
            p.circ(x, y - 30, 66, fill=(90, 92, 96))
            for k in range(8): a, b, q, r = DOTS[k]; p.circ(x - 40 + 80 * a, y - 70 + 80 * b, 9, fill=ink)
        elif i == 1:
            p.rect(x - 62, y - 130, x + 62, y + 84, fill=(70, 72, 76), r=30); p.rect(x - 22, y - 154, x + 22, y - 126, fill=ink)
            p.poly([(x, y - 76), (x - 46, y + 6), (x + 46, y + 6)], fill=AMB); p.rect(x - 6, y - 50, x + 6, y - 20, fill=ink); p.circ(x, y - 7, 7, fill=ink)
        else:
            p.poly([(x - 128, y + 100), (x - 40, y - 56), (x + 40, y - 56), (x + 128, y + 100)], fill=(84, 66, 58)); p.circ(x, y - 56, 40, fill=ink, ry=11)
            for k in range(12): a, b, q, r = DOTS[k + 20]; v = (t * .25 + a) % 1; p.circ(x - 30 + 60 * b + 30 * v, y - 66 - 90 * v, 12 + 20 * v, fill=(150, 148, 146, int(170 * (1 - v))))
        p.text(x, y + 160, name, 40, ink, stroke=0)
        if stamp and i < len(stamp) and stamp[i]:
            at = stamp_at if (stamp_at is not None and i == focus) else -1
            if t > at:
                k = cl((t - at) / .2); sz = 58 * (1.6 - .6 * k)
                w = len(stamp[i]) * sz * .34 + 24
                p.rect(x - w, y - 70, x + w, y + 10, outline=RED, width=8, r=10); p.text(x, y - 30, stamp[i], sz, RED, stroke=2)
    return im


def crater(t, D, red=0.0, red0=None, drop=False, wave=False, sample=False):
    """the lake seen from the front, in its rock bowl"""
    u = t / D
    r = red if red0 is None else red0 + (red - red0) * ease((t - .8) / 2.2)
    im = bg((86, 122, 156), (178, 198, 206)); p = Pen(im, 1.02 + .08 * u, 640, 380)
    p.poly(ridge(230, 36, 2), fill=(104, 134, 118))
    p.poly([(-200, 250), (210, 190), (330, 430), (950, 430), (1070, 190), (1480, 260), (1480, 900), (-200, 900)], fill=(92, 78, 66))
    level = 430 + (26 * ease((t - 1.5) / 1.5) if drop else 0)
    water = mix((34, 118, 146), (150, 68, 42), r)
    p.poly([(330, 430), (950, 430), (1000, 560), (880, 640), (400, 640), (280, 560)], fill=(64, 52, 46))
    p.circ(640, level + 90, 330, fill=water, ry=90)
    for i in range(34):
        a, b, q, s = DOTS[i + 40]; x = 370 + 520 * a + 14 * math.sin(t + i); y = level + 40 + 110 * b
        p.line([(x, y), (x + 20 + 40 * q, y)], mix(water, ICE, .3) + (150,), 3)
    if drop:
        k = ease((t - 1.5) / 1.5)
        p.line([(268, 430), (268, 430 + 90)], ICE, 3); p.arrow(268, 430, 268, 456 + 60 * k, AMB, 6, 16, k)
        p.text(225, 480, 'about 1 m lower', 28, AMB, anchor='rm', alpha=k)
    if wave:
        k = ease((t - 1.0) / 2.0)
        for i in range(150):
            a, b, q, s = DOTS[i + 200]
            if b < k: p.circ(940 + 150 * b + 70 * a, 440 - 250 * b + 20 * q, 4 + 9 * s, fill=(237, 244, 250, 150))
        p.arrow(1180, 440, 1180, 440 - 245, ICE, 5, 18, k); p.text(1160, 160, 'about 25 m up', 32, ICE, anchor='rm', alpha=k)
        p.mono(1000, 130, 'south shore', 24, AMB, alpha=k)
    if sample:
        k = ease((t - .5) / 1.4); y = 600 - 300 * k
        p.line([(640, -40), (640, y - 110)], (220, 220, 220), 3)
        p.rect(575, y - 110, 705, y + 140, fill=(60, 140, 160, 215), outline=ICE, width=4, r=30)
        p.rect(610, y - 140, 670, y - 108, fill=AMB, r=8)
        bubbles(p, t, 588, 692, y - 100, y + 128, int(12 + 120 * k), 90 + 160 * k, (2, 8), ICE, 230)
    if red0 is None and red > .5 and not sample: p.pop(640, 100, 'the surface turned rusty red', 34, AMB, t, .5)
    return im


def molecule(p, x, y, r, t):
    for s in (-1, 1): p.circ(x + s * r * 1.35, y, r * .72, fill=(236, 92, 74), outline=DARK, width=3); p.line([(x + s * r * .5, y), (x + s * r * .8, y)], ICE, r * .3)
    p.circ(x, y, r, fill=(70, 76, 96), outline=ICE, width=3)
    p.text(x, y, 'C', r, ICE)
    for s in (-1, 1): p.text(x + s * r * 1.35, y, 'O', r * .8, ICE)


def co2(t, D, mode='intro'):
    im = bg((16, 34, 58), (5, 10, 22)); p = Pen(im, 1 + .06 * t / D)
    dust(p, t, AMB, 70, 60, 14)
    molecule(p, 640, 270 + 12 * math.sin(t * 1.5), 80 * ease(t / .5), t)
    p.pop(640, 110, 'CARBON DIOXIDE', 54, AMB, t, .3)
    items = [('in fizzy drinks', 300), ('in your breath', 980)]
    for i, (s, x) in enumerate(items):
        at = 1.6 + 1.7 * i
        if t < at: continue
        if i == 0:
            p.rect(250, 420, 350, 610, fill=(20, 92, 112), outline=ICE, width=4, r=18); p.rect(280, 385, 320, 424, fill=(20, 92, 112), outline=ICE, width=4)
            bubbles(p, t, 262, 338, 430, 600, 40, 80, (2, 7))
        else:
            p.circ(930, 500, 70, fill=(40, 74, 108), outline=ICE, width=4)
            for k in range(24): v = (t * .45 + k / 24) % 1; p.circ(1000 + 190 * v, 510 + 40 * math.sin(k * 3 + v * 5) * v, 4 + 16 * v, outline=(237, 244, 250, int(220 * (1 - v))), width=2)
        p.text(x, 370, s, 34, CY)
    return im


# ---------------------------------------------------------------- the lake cut open
def bowl(y):   # left wall x at depth y
    return 250 + (y - 120) / 380 * 110 if y < 500 else 360 + (y - 500) / 100 * 160


def section(t, D, magma=False, cracks=0, springs=0, gas=0.0, gas0=None, leak=False, bub=0, layers=0, mixing=False, sun=None, title=None, sub=None, blob=0, runaway=0, pipe=0, rise=None, gauge=False, depth_line=None, warm=False, zoom=1.0, zoom1=None, cy=360, cy1=None):
    u = ease(t / D)
    im = bg((18, 36, 60), (10, 20, 34))
    z = zoom + ((zoom1 if zoom1 is not None else zoom * 1.06) - zoom) * u
    p = Pen(im, z, 640, cy + ((cy1 if cy1 is not None else cy) - cy) * u)
    p.poly([(-200, 120), (250, 120), (360, 500), (520, 600), (760, 600), (920, 500), (1030, 120), (1480, 120), (1480, 1100), (-200, 1100)], fill=ROCK)
    for i in range(60):
        a, b, q, r = DOTS[i + 300]; x, y = a * 1600 - 160, 140 + b * 800
        if x < bowl(min(y, 600)) - 20 or x > 1280 - bowl(min(y, 600)) + 20 or y > 620: p.circ(x, y, 4 + 16 * q, fill=(46, 36, 34), ry=3 + 7 * r)
    for i in range(48):
        y0 = 120 + i * 10; v = i / 47
        col = mix((40, 138, 162), (6, 28, 50), v)
        if layers: col = mix(col, (70, 170, 180) if v < .35 else (16, 22, 58), ease((t - layers) / 1.0) * .8)
        p.poly([(bowl(y0), y0), (1280 - bowl(y0), y0), (1280 - bowl(y0 + 10), y0 + 10.8), (bowl(y0 + 10), y0 + 10.8)], fill=col)
    p.line([(bowl(120), 122), (1280 - bowl(120), 122)], (170, 230, 236), 4)
    # dissolved gas
    g = gas if gas0 is None else gas0 + (gas - gas0) * u
    for i in range(int(1100 * g)):
        a, b, q, r = DOTS[i]
        y = 140 + 450 * b ** .5 if b > .02 else 560
        x = bowl(y) + 12 + a * (1280 - 2 * bowl(y) - 24)
        p.circ(x + 3 * math.sin(t * 1.6 + i), y + 2 * math.cos(t * 1.3 + i), 1.6 + 2.4 * r, fill=AMB + (int(120 + 130 * (y - 140) / 450),))
    if magma:
        for i in range(30):
            y0 = 790 + i * 8; p.rect(-200, y0, 1480, y0 + 9, fill=mix((255, 110, 30), (140, 34, 6), i / 30))
        p.poly([(-200, 820)] + [(x, 790 + 16 * math.sin(x * .02 + t * 1.5)) for x in range(-200, 1481, 30)] + [(1480, 820)], fill=(255, 146, 50))
        bubbles(p, t, 300, 980, 795, 900, 40, 26, (4, 12), (255, 220, 120), 200)
        p.mono(1090, 750, 'MAGMA', 30, AMB)
    if cracks:
        for k, x0 in enumerate((500, 640, 790)):
            pts = [(x0 + 24 * math.sin(j * 2.3 + k) + (640 - x0) * j / 14, 790 - 190 * j / 7) for j in range(8)]
            p.line(pts, (20, 14, 14), 12)
            if t > cracks:
                for i in range(14):
                    v = ((t - cracks) * .3 + i / 14) % 1
                    if v < ease((t - cracks) / 2):
                        j = min(6, int(v * 7)); f = v * 7 - j
                        p.circ(pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f, 6, fill=AMB)
    if springs and t > springs:
        for x0 in (520, 640, 760):
            for i in range(34):
                v = ((t - springs) * .16 + i / 34) % 1
                p.circ(x0 + 70 * v * math.sin(i * 7.1), 600 - 230 * v, 3 + 2 * math.sin(i), fill=(120, 230, 240, int(230 * (1 - v))))
        p.mono(1110, 600, 'springs', 26, CY); p.arrow(1050, 600, 800, 598, CY, 4, 14, ease((t - springs) / .8))
    if leak: bubbles(p, t, 420, 860, 130, 590, 26, 55, (3, 10), ICE, 200)
    if bub: bubbles(p, t, 380, 900, 130, 590, bub, 130, (3, 13), ICE, 210, 5)
    if sun == 'winter' or sun == 'tropic':
        warm_ = sun == 'tropic'
        p.circ(140, 0 + 40, 30 if not warm_ else 44, fill=AMB if warm_ else (190, 215, 235))
        for k in range(10): a = k * math.pi / 5 + t * .2; p.line([(140 + 56 * math.cos(a), 40 + 56 * math.sin(a)), (140 + 74 * math.cos(a), 40 + 74 * math.sin(a))], AMB if warm_ else (190, 215, 235), 5)
    if mixing:
        k = ease((t - 1.0) / 1.5)
        for side in (-1, 1):
            cxm = 640 + side * 145
            for j in range(3):
                a0 = t * 1.1 * side + j * 2.1
                arc = [(cxm + side * 0 + 115 * math.cos(a0 + side * s * .1), 320 + 130 * math.sin(a0 + side * s * .1)) for s in range(int(14 * k) + 1)]
                p.line(arc, (170, 232, 240, 190), 9)
                if len(arc) > 1:
                    (x1, y1), (x2, y2) = (arc[-2], arc[-1]) if side > 0 else (arc[-2], arc[-1])
                    a = math.atan2(y2 - y1, x2 - x1); p.poly([(x2 + 22 * math.cos(a), y2 + 22 * math.sin(a)), (x2 + 14 * math.cos(a + 2), y2 + 14 * math.sin(a + 2)), (x2 + 14 * math.cos(a - 2), y2 + 14 * math.sin(a - 2))], fill=ICE)
        bubbles(p, t, 420, 860, 130, 590, int(14 * k), 70, (3, 9))
    if layers:
        k = ease((t - layers) / .8)
        p.line([(bowl(290) + 6, 290), (1280 - bowl(290) - 6, 290)], ICE + (int(230 * k),), 3)
        p.text(640, 205, 'warm, light', 36, ICE, alpha=k); p.text(640, 390, 'heavy, full of gas', 36, AMB, alpha=k)
    if blob:
        k = ease((t - blob) / max(2., D - blob - .5)); y = 520 - 330 * k ** 1.6; r = 34 + 66 * k
        if t > blob - .6:
            p.circ(640, y, r, fill=(120, 214, 228, 170), outline=ICE, width=3)
            for i in range(int(4 + 90 * k)):
                a, b, q, s = DOTS[i + 600]; p.circ(640 + (a - .5) * 1.7 * r, y + (b - .5) * 1.7 * r, 2 + 8 * s * k, outline=(255, 255, 255, 235), width=2)
            p.arrow(640 + r + 40, y + 70, 640 + r + 40, y - 30 - 70 * k, AMB, 6 + 8 * k, 22 + 14 * k)
    if runaway:
        k = ease((t) / max(1., D * .8)) if runaway == 1 else 1.0
        w = 40 + 120 * k
        p.poly([(640 - w * .5, 590), (640 - w, 590 - 470 * k), (640 + w, 590 - 470 * k), (640 + w * .5, 590)], fill=(200, 238, 244, 110))
        bubbles(p, t, 640 - w * .8, 640 + w * .8, 590 - 470 * k, 590, int(60 + 180 * k), 150 + 200 * k, (3, 14), ICE, 220, 9)
        for side in (-1, 1):
            for j in range(3): v = (t * .5 + j / 3) % 1; p.arrow(640 + side * (w + 190 - 130 * v), 580 - 150 * v - 20 * j, 640 + side * (w + 130 - 130 * v), 540 - 150 * v - 20 * j, CY + (200,), 5, 15)
        if runaway == 2:
            for i in range(260):
                a, b, q, s = DOTS[i + 100]; v = (t * (.45 + q * .4) + b) % 1
                p.circ(640 + (a - .5) * 620 * v, 130 - 420 * v + 330 * v * v, 3 + 9 * s, fill=(237, 244, 250, int(220 * (1 - v))))
    if pipe:
        k = ease(t / 1.6) if pipe == 1 else 1.0
        p.rect(585, 92, 695, 122, fill=(120, 92, 62), r=5)
        bot = 100 + 440 * k
        p.rect(625, 60, 655, bot, fill=(120, 132, 146), outline=ICE, width=3, r=4)
        if pipe >= 2:
            flow = ease((t - .5) / 1.5)
            for i in range(60):
                a, b, q, s = DOTS[i + 700]; y = bot - ((b * (bot - 60) + t * (90 + 60 * q)) % (bot - 60)) * 1.0
                hi = (bot - y) / (bot - 60)
                if hi < flow * 1.05: p.circ(640 + (a - .5) * 16, y, 2 + 8 * hi * s, fill=(237, 244, 250, 240))
        if pipe >= 3:
            for i in range(240):
                a, b, q, s = DOTS[i]; v = (t * (.6 + q * .4) + b) % 1
                p.circ(640 + (a - .5) * 300 * v, 60 - 230 * v + 260 * v * v, 2 + 6 * s, fill=(237, 244, 250, int(230 * (1 - v))))
    if gauge:
        k = ease((t - .6) / max(2.0, D * .6)); y = 122 + 470 * k
        for m in (0, 50, 100, 150, 200):
            my = 122 + m / 200 * 470; p.line([(1050, my), (1076, my)], ICE, 2); p.mono(1086, my, '%d m' % m, 22, ICE, 'lm')
        p.line([(1040, 122), (1040, y)], AMB, 8); p.circ(640, y, 24, fill=AMB, outline=ICE, width=4)
        p.line([(664, y), (1040, y)], AMB + (150,), 2)
        by = min(y, 520); p.rect(380, by - 44, 600, by + 44, fill=(8, 11, 18, 225), r=14); p.text(490, by - 14, '%d atm' % round(1 + 20 * k), 40, AMB, 'mono.ttf'); p.mono(490, by + 26, 'pressure', 19, ICE)
    q = Pen(im)
    if title: q.rect(300, 32, 980, 124 if sub else 92, fill=(5, 10, 20, int(190 * cl((t - .4) * 4))), r=18); q.pop(640, 62, title, 40, ICE, t, .4)
    if sub: q.mono(640, 104, sub, 24, CY, alpha=cl((t - .8) * 3))
    return im


# ---------------------------------------------------------------- bottle and graph
def bottle(t, D, opened=None, title=None):
    im = bg((12, 30, 50), (5, 10, 20)); u = t / D; p = Pen(im, 1.05 + .1 * u, 640, 380)
    dust(p, t, CY, 60, 50)
    shake = 0
    op = opened is not None and t > opened
    p.rect(540 + shake, 250, 740 + shake, 660, fill=(20, 92, 112), outline=ICE, width=5, r=56); p.rect(600, 150, 680, 262, fill=(20, 92, 112), outline=ICE, width=5, r=8)
    lift = 170 * ease((t - opened) / .5) if opened is not None else 0
    if opened is None or t < opened + 2: p.rect(590 + lift * .5, 128 - lift, 690 + lift * .5, 158 - lift, fill=AMB, r=8)
    p.rect(560, 320, 580, 620, fill=(237, 244, 250, 40), r=8)
    if op:
        for i in range(520):
            x, y, q, r = DOTS[i + 100]; age = t - opened - q * 1.2
            if age <= 0: continue
            yy = 640 - y * 370 - age * (150 + 240 * q)
            if yy > 262: p.circ(555 + x * 170 + 4 * math.sin(age * 9 + i), yy, 2 + 8 * q * cl(age), outline=(237, 244, 250, 230), width=2)
            elif yy > -60: p.circ(640 + (x - .5) * (60 + max(0, 180 - yy)), yy, 4 + 9 * q, fill=(237, 244, 250, 210))
    q = Pen(im)
    if title: q.pop(640, 70, title, 40, AMB if op else CY, t, .3, 'mono.ttf')
    if opened is None and t > 2.2:
        q.pop(240, 340, 'no bubbles', 36, ICE, t, 2.2)
        q.pop(1040, 440, 'gas is hidden inside', 36, AMB, t, 3.6)
        for i in range(90):
            x, y, qq, r = DOTS[i + 900]; q.circ(560 + 160 * x, 290 + 340 * y, 3, fill=AMB + (int(180 * ease((t - 3.6) / 1)),))
    return im


def graph(t, D):
    im = bg((12, 28, 46), (5, 10, 20)); p = Pen(im, 1 + .05 * t / D, 640, 370); u = t / D
    p.rect(260, 160, 420, 580, outline=ICE, width=4, r=16)
    fill = ease((t - 1.0) / (D * .7)); limit = 300
    top = 580 - (580 - limit) * min(1.0, fill * 1.04)
    p.rect(266, top, 414, 574, fill=(20, 92, 112), r=10)
    for i in range(int(170 * fill)):
        a, b, q, r = DOTS[i]; p.circ(276 + 128 * a, 574 - (574 - top) * b, 2 + 2 * r, fill=AMB)
    for x in range(230, 1060, 36): p.line([(x, limit), (x + 20, limit)], RED, 5)
    p.text(760, limit - 40, 'THE LIMIT', 46, RED)
    over = fill > .96
    p.pop(760, limit + 90, 'under it: nothing happens', 36, ICE, t, 1.2)
    if over:
        at = 1.0 + D * .7 * .93
        p.pop(760, limit + 160, 'reach it: bubbles', 44, AMB, t, at)
        bubbles(p, t, 270, 410, 200, 570, 46, 190, (4, 13))
    return im


def question(t, D, lines=('Why don\'t all lakes', 'do this?'), mark=True):
    im = bg((14, 30, 52), (4, 8, 18)); p = Pen(im, 1 + .08 * t / D)
    for i in range(26):
        x, y, q, r = DOTS[i + 50]; k = ((t * .06 + q) % 1)
        p.circ(x * 1280, (y * 900 - t * 30) % 900 - 90, 24 + 40 * r, fill=(32, 120, 150, 60), ry=12 + 18 * r)
    if mark: p.text(640, 260, '?', 320 * (.8 + .2 * ease(t / .5)), AMB)
    for i, s in enumerate(lines): p.pop(640, (470 if mark else 300) + 70 * i, s, 58, ICE, t, .3 + .5 * i)
    return im


# ---------------------------------------------------------------- trigger
def triggers(t, D, focus=0, solo=False):
    im = bg((14, 26, 44), (5, 9, 18)); xs = (250, 640, 1030)
    k = ease(t / 1.0)
    p = Pen(im, 1.0 + .42 * k * (focus >= 0), 640 + (xs[max(focus, 0)] - 640) * k * (focus >= 0), 390)
    for i, name in enumerate(('LANDSLIDE', 'RAIN', 'VENT')):
        x = xs[i]; on = focus < 0 or focus == i
        p.rect(x - 170, 190, x + 170, 590, fill=(20, 40, 64), outline=AMB if focus == i else (70, 100, 128), width=4, r=18)
        p.rect(x - 160, 320, x + 160, 540, fill=(22, 90, 116)); p.poly([(x - 160, 540), (x - 160, 320), (x - 70, 540)], fill=ROCK); p.poly([(x + 160, 540), (x + 160, 320), (x + 70, 540)], fill=ROCK); p.rect(x - 160, 525, x + 160, 560, fill=ROCK)
        v = (t * .35) % 1 if focus == i else .45
        if i == 0:
            for j, (dx, dy, r) in enumerate(((-4, 0, 26), (28, -18, 17), (-26, -26, 13))):
                p.circ(x - 130 + dx + 100 * v, 290 + dy + 190 * v * v, r, fill=(110, 90, 76))
            p.arrow(x + 10, 500, x + 30, 380, ICE, 7, 18, ease(v * 1.6))
        elif i == 1:
            for j in range(3): p.circ(x - 90 + 50 * j, 235, 36, fill=(150, 164, 184), ry=24)
            for j in range(30):
                a, b, q, r = DOTS[j]; y = 250 + ((b * 100 + t * 180) % 100); p.line([(x - 130 + 150 * a, y), (x - 134 + 150 * a, y + 14)], (170, 220, 250), 2)
            p.arrow(x - 70, 340, x - 40, 500, (150, 200, 255), 8, 20, ease(v * 1.6))
        else:
            p.poly([(x - 40, 540), (x - 12, 505), (x + 12, 505), (x + 40, 540)], fill=(160, 70, 30))
            bubbles(p, t, x - 30, x + 30, 330, 505, 20 if on else 6, 90, (3, 11))
        p.text(x, 214, name, 32, ICE if on else (130, 150, 170))
    return im


# ---------------------------------------------------------------- air, cloud, body
def weights(t, D):
    im = bg((16, 30, 50), (6, 10, 20)); p = Pen(im, 1.02 + .06 * t / D, 640, 370)
    k = ease((t - 1.0) / 1.0); tilt = 80 * k + 6 * math.sin(t * 4) * math.exp(-max(0, t - 2) * 1.2) * k
    p.poly([(640, 330), (590, 640), (690, 640)], fill=(90, 100, 120))
    a, b = (360, 330 - tilt), (920, 330 + tilt); p.line([a, b], ICE, 12); p.circ(640, 330, 16, fill=AMB)
    for (x, y), name, col, n in ((a, 'AIR', (120, 180, 220), 10), (b, 'CO₂', AMB, 15)):
        p.line([(x, y), (x - 100, y + 150)], (170, 180, 195), 3); p.line([(x, y), (x + 100, y + 150)], (170, 180, 195), 3); p.rect(x - 120, y + 150, x + 120, y + 168, fill=ICE, r=8)
        for i in range(n): a_, b_, q, r = DOTS[i + (0 if name == 'AIR' else 40)]; p.circ(x - 85 + 170 * a_, y + 70 + 70 * b_, 15, fill=col + (220,))
        p.text(x, y + 215, name, 46, col)
    p.pop(640, 100, '1.5 times heavier than air', 48, AMB, t, 1.8)
    return im


ROUTES = [[(590, 330), (500, 420), (470, 520), (360, 610), (300, 760)], [(690, 340), (800, 420), (830, 520), (960, 560), (1120, 640), (1300, 660)], [(640, 290), (700, 190), (820, 150), (900, 60), (1000, -20)]]


def along(pts, u):
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; s = u * sum(L); out = [pts[0]]
    for a, b, l in zip(pts, pts[1:], L):
        if s <= 0: break
        k = min(1, s / l); out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); s -= l
    return out


_TER = []


def terrain():
    if not _TER:
        rng = np.random.default_rng(5)
        def noise(cell):
            a = Image.fromarray((rng.random((900 // cell + 2, 1600 // cell + 2)) * 255).astype('uint8'))
            return np.asarray(a.resize((1600, 900), Image.BICUBIC), float) / 255
        h = (noise(220) + .5 * noise(110) + .25 * noise(55)) / 1.75
        m = Image.new('L', (1600, 900), 0); d = ImageDraw.Draw(m)
        for r in ROUTES: d.line([((x + 160) , (y + 90)) for x, y in r], fill=255, width=70, joint='curve')
        h -= np.asarray(m.filter(ImageFilter.GaussianBlur(30)), float) / 255 * .22
        gy, gx = np.gradient(h); shade = np.clip(.62 + (-gx - gy) * 36, .2, 1.15); v = np.clip((h - .2) / .8, 0, 1)[..., None]
        col = (np.array((30, 58, 50.)) * (1 - v) + np.array((128, 108, 80.)) * v) * shade[..., None]
        _TER.append(Image.fromarray(np.clip(col, 0, 255).astype('uint8')))
    return _TER[0]


def cloudmap(t, D, flow0=0.0, flow=1.0, label=None, ring20=False, speed=False, z0=1.25, z1=1.0):
    z = z0 + (z1 - z0) * ease(t / D)
    ter = terrain(); w, h = 1280 / z, 720 / z; x0, y0 = 160 + 640 - w / 2, 90 + 360 - h / 2
    im = ter.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
    p = Pen(im, z, 640, 360)
    f = flow0 + (flow - flow0) * ease(t / (D * .85))
    layer = Image.new('RGBA', (W, H)); q = Pen(layer, z, 640, 360)
    for k, r in enumerate(ROUTES[:2]):
        pts = along(r, f)
        q.line(pts, (214, 232, 240, 120), 56)
        for i in range(70):
            a, b, qq, rr = DOTS[i + k * 90]; v = (a + t * .16) % 1; x, y = along(r, v * f)[-1]
            q.circ(x + (b - .5) * 70, y + (qq - .5) * 70, 9 + 16 * rr, fill=(230, 242, 250, 100))
    im.paste(layer, (0, 0), layer.filter(ImageFilter.GaussianBlur(7 * K)))
    p.circ(640, 312, 58, fill=(16, 82, 112), outline=CY, width=3, ry=42)
    p.text(640, 236, 'LAKE NYOS', 28, ICE, 'mono.ttf')
    for i in range(30):
        a, b, qq, rr = DOTS[i + 800]; r = ROUTES[i % 2]; x, y = along(r, .15 + .8 * a)[-1]; x += (b - .5) * 110; y += (qq - .5) * 90
        p.rect(x - 7, y - 6, x + 7, y + 7, fill=AMB)
    if ring20:
        k = ease((t - 2.0) / 1.5); p.circ(640, 312, 420 * k, outline=AMB, width=3, ry=300 * k); p.text(1040, 120, '20+ km', 52, AMB, alpha=k)
    s = Pen(im)
    if speed: s.pop(300, 110, 'faster than you can run', 40, ICE, t, 1.4)
    if label: s.pop(640, 120, label, 40, ICE, t, .4)
    s.mono(1262, 700, 'illustration, not a real map', 16, (200, 210, 220), 'rm')
    return im


def meter(t, D, steps=(0, 1, 2, 3)):
    """what more CO2 does: a gauge, no people"""
    im = bg((16, 26, 46), (6, 9, 18)); p = Pen(im, 1.0 + .05 * t / D)
    p.rect(250, 100, 340, 560, fill=(20, 34, 56), outline=ICE, width=4, r=45)
    rows = [('normal air: 0.04%', 'you notice nothing', 505, (120, 200, 160)), ('a few %', 'hard breathing, headache', 390, AMB),
            ('about 10%', 'people can pass out', 275, (255, 120, 60)), ('far above that', 'collapse within breaths', 160, RED)]
    lv = 530
    for i, (a, b, y, col) in enumerate(rows):
        at = .4 + i * (D - 2.0) / max(1, len(rows) - 1) if len(steps) > 1 else -1 + i * .3
        if i in steps and t > at:
            k = ease((t - at) / .7); lv = lv + (y - lv) * k
            p.line([(350, y), (390, y)], col, 5); p.text(410, y - 16, a, 40, col, anchor='lm'); p.text(410, y + 26, b, 30, ICE, anchor='lm')
    col = mix((120, 200, 160), RED, (505 - lv) / 350)
    p.rect(262, lv, 328, 548, fill=col, r=30)
    p.mono(640, 52, 'CARBON DIOXIDE IN THE AIR', 28, CY)
    return im


def room(t, D, high=False):
    """a bedroom or a hillside: the gas lies low"""
    im = bg((12, 16, 30), (8, 10, 18)); u = t / D
    if not high:
        p = Pen(im, 1.04 + .06 * u, 640, 380)
        p.rect(180, 130, 1100, 620, fill=(34, 34, 52), outline=(100, 100, 130), width=6)
        p.rect(780, 190, 960, 340, fill=(12, 22, 48), outline=(150, 150, 180), width=6); p.circ(900, 240, 22, fill=ICE)
        p.rect(260, 520, 620, 560, fill=(120, 80, 60)); p.rect(270, 490, 610, 522, fill=(160, 170, 196), r=12); p.rect(280, 468, 370, 496, fill=ICE, r=14)
        for x in (270, 600): p.rect(x, 560, x + 18, 620, fill=(100, 66, 50))
        p.rect(880, 500, 1010, 520, fill=(120, 80, 60)); p.rect(900, 520, 912, 620, fill=(100, 66, 50)); p.rect(978, 520, 990, 620, fill=(100, 66, 50))
        p.rect(938, 440, 952, 500, fill=ICE)
        level = 620 - 250 * ease((t - .5) / (D * .7))
        if level > 440: p.poly([(945, 412 + 4 * math.sin(t * 9)), (935, 436), (955, 436)], fill=AMB)
        p.rect(184, level, 1096, 616, fill=(190, 225, 240, 90))
        for i in range(120):
            a, b, q, r = DOTS[i]; y = level + b * (616 - level); p.circ(190 + 900 * a + 8 * math.sin(t + i), y, 8 + 14 * r, fill=(214, 236, 246, 40))
        p.pop(640, 90, 'it fills the low places first', 40, ICE, t, .8)
    else:
        p = Pen(im, 1.02 + .06 * u, 640, 370)
        p.poly([(-200, 900), (-200, 640), (320, 620), (900, 250), (1480, 230), (1480, 900)], fill=(42, 68, 52))
        for hx, hy in ((230, 588), (1040, 204)):
            p.rect(hx - 36, hy, hx + 36, hy + 44, fill=(126, 92, 66)); p.poly([(hx - 48, hy), (hx, hy - 34), (hx + 48, hy)], fill=(86, 52, 42)); p.rect(hx - 9, hy + 12, hx + 9, hy + 32, fill=AMB)
        k = ease((t - .5) / (D * .6)); level = 700 - 190 * k
        p.poly([(-200, 700), (-200, level), (540, level + 20), (400, 700)], fill=(196, 228, 242, 110))
        for i in range(150):
            a, b, q, r = DOTS[i]; p.circ(-60 + 560 * a + 10 * math.sin(t + i), level + 10 + b * 90, 12 + 20 * r, fill=(214, 236, 246, 50))
        p.arrow(660, 560, 660, 300, AMB, 6, 20, ease((t - 1.5) / 1.0)); p.pop(540, 280, 'higher ground', 36, AMB, t, 1.8)
        p.pop(640, 90, 'HEIGHT SAVED LIVES', 50, ICE, t, .3)
    return im


# ---------------------------------------------------------------- Kivu and ending
def depth(t, D, gases=False, power=False):
    im = bg((34, 60, 90), (12, 24, 40)); p = Pen(im, 1 + .05 * t / D, 640, 370)
    top = 150
    p.rect(-200, top, 1480, 900, fill=(16, 52, 78))
    k = ease((t - .5) / 1.8)
    for x, d, name, val, col in ((380, 210, 'Lake Nyos', 'about 210 m', (40, 138, 162)), (860, 480, 'Lake Kivu', 'about 480 m', (48, 164, 190))):
        w = 80 if x < 600 else 210
        p.poly([(x - w, top), (x + w, top), (x + w * .55, top + d * k), (x - w * .55, top + d * k)], fill=col, outline=ICE, width=3)
        p.text(x, top - 62, name, 36, ICE); p.mono(x, top - 24, val, 24, AMB)
        if gases and x > 600:
            for i in range(230):
                a, b, q, r = DOTS[i]; y = top + d * (.45 + .53 * b); hw = w - (w * .45) * (y - top) / d - 10
                p.circ(x + (a - .5) * 2 * hw, y + 3 * math.sin(t * 2 + i), 3 + 2 * r, fill=(AMB if i % 3 else (180, 120, 255)) + (230,))
    if gases:
        p.pop(560, 420, 'carbon dioxide', 28, AMB, t, .8); p.pop(560, 465, 'methane: can burn', 28, (190, 140, 255), t, 2.0)
    if power:
        k = ease((t - 1.0) / 1.2)
        p.rect(1010, 122, 1110, 150, fill=(120, 92, 62)); p.rect(1052, 140, 1066, 140 + 380 * k, fill=(120, 132, 146))
        p.line([(1080, 126), (1200, 96)], ICE, 3); glow(im, 1215, 80, 70, (255, 190, 80), k * (.8 + .2 * math.sin(t * 6)))
        p.circ(1215, 80, 18, fill=AMB); p.mono(1190, 40, 'electricity', 24, AMB)
    return im


def endcard(t, D):
    im = bulge(t, D, 0, 30, z0=1.0, z1=1.12)
    p = Pen(im); p.rect(-10, -10, 1290, 730, fill=(3, 9, 18, int(120 * ease(t / .6))))
    p.pop(640, 250, 'Would you live beside this lake?', 56, ICE, t, .4)
    p.pop(640, 350, 'Tell me why.', 44, AMB, t, 1.8)
    p.pop(640, 470, 'BRAINQUAKE', 64, CY, t, 3.6, 'head.ttf')
    return im
