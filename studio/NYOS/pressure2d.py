"""2D pressure scene sample, 12 s.  pressure2d.py <frames dir> [seconds to snapshot ...]"""
import sys, os, math, random; from PIL import Image, ImageDraw, ImageFont
W, H, S, FPS = 1280, 720, 2, 30
FD = os.path.dirname(os.path.abspath(__file__)) + '/../SMOKING_FRIEND/assets/fonts/'
NAVY, ICE, AMB, CY, ROCK = (7, 19, 33), (237, 244, 250), (255, 181, 71), (53, 217, 232), (58, 46, 42)
cl = lambda x: min(1., max(0., x)); ease = lambda x: cl(x) ** 2 * (3 - 2 * cl(x))
def font(n, s):
    f = ImageFont.truetype(FD + n, max(6, int(s)))
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f
R = random.Random(4); DOTS = [(R.random(), R.random(), R.random()) for _ in range(1400)]
def frame(t):
    im = Image.new('RGB', (W * S, H * S), NAVY); d = ImageDraw.Draw(im, 'RGBA')
    k = ease((t - 4.0) / 1.4); cx = 640 + 1400 * k; z = 1 + .06 * ease(t / 4) * (1 - k) + .05 * ease((t - 8.5) / 3.5)
    P = lambda x, y: (((x - cx) * z + 640) * S, ((y - 360) * z + 360) * S)
    def box(x0, y0, x1, y1, r=0, **kw): d.rounded_rectangle((*P(x0, y0), *P(x1, y1)), radius=r * z * S, **kw)
    def circ(x, y, r, **kw): a, b = P(x, y); q = r * z * S; d.ellipse((a - q, b - q, a + q, b + q), **kw)
    def text(x, y, s, sz, col, f='head.ttf', anchor='mm'): d.text(P(x, y), s, font=font(f, sz * z * S), fill=col, anchor=anchor, stroke_width=int(sz * S / 11), stroke_fill=NAVY)
    for i in range(70): x, y, q = DOTS[i]; circ(x * 2800, (y * 720 - t * 8 * (1 + q)) % 720, 1 + q * 1.6, fill=(53, 217, 232, 60))
    # ---- the bottle
    op = cl((t - 2.3) / .25)
    box(560, 250, 720, 610, 46, fill=(20, 92, 112, 255), outline=ICE, width=4 * S); box(608, 170, 672, 262, 8, fill=(20, 92, 112, 255), outline=ICE, width=4 * S)
    lift = 150 * ease((t - 2.3) / .5); box(600, 150 - lift, 680, 176 - lift, 6, fill=AMB)
    if op:
        for i in range(420):
            x, y, q = DOTS[i + 100]; age = (t - 2.3 - q * .9)
            if age <= 0: continue
            yy = 590 - y * 320 - age * (140 + 220 * q)
            if yy > 262: circ(572 + x * 136 + 4 * math.sin(age * 9 + i), yy, 2 + 6 * q * cl(age), outline=(237, 244, 250, 220), width=2 * S)
            elif yy > -40: circ(640 + (x - .5) * (50 + max(0, 180 - yy) * .9), yy, 3 + 8 * q, fill=(237, 244, 250, 200))
    box(575, 300, 592, 560, 8, fill=(237, 244, 250, 40))
    text(640, 90, 'CLOSED BOTTLE' if t < 2.3 else 'PRESSURE DROPS', 34, CY if t < 2.3 else AMB, 'mono.ttf')
    # ---- the lake, cut open
    L, Rr, TOP, BOT = 1620, 2460, 100, 590
    d.polygon([P(*p) for p in ((1400, 90), (L, TOP), (L + 90, 450), (L + 240, BOT), (Rr - 240, BOT), (Rr - 90, 450), (Rr, TOP), (2700, 90), (2700, 760), (1400, 760))], fill=ROCK)
    wall = lambda y: L + (y - TOP) / (450 - TOP) * 90 if y < 450 else L + 90 + (y - 450) / 140 * 150
    for i in range(54):
        y0 = TOP + i * 10; u = i / 53; col = tuple(int(a + (b - a) * u) for a, b in zip((38, 140, 165), (6, 30, 52)))
        d.polygon([P(*p) for p in ((wall(y0), y0), (Rr + L - wall(y0), y0), (Rr + L - wall(y0 + 10), y0 + 10.6), (wall(y0 + 10), y0 + 10.6))], fill=col)
    dive = ease((t - 5.4) / 3.6); depth = 200 * dive; y = TOP + dive * (BOT - TOP - 40)
    for i in range(1400):
        x, q, r = DOTS[i]; yy = TOP + 20 + (BOT - TOP - 40) * q ** .45
        if yy > y + 30: continue
        w0 = wall(yy) + 14; xx = w0 + x * (Rr + L - 2 * wall(yy) - 28)
        circ(xx + 3 * math.sin(t * 2 + i), yy + 2 * math.cos(t * 1.7 + i), 1.5 + 2.6 * r, fill=(255, 181, 71, int(90 + 160 * cl((yy - TOP) / 500))))
    for m in (0, 50, 100, 150, 200):
        my = TOP + m / 200 * (BOT - TOP - 40); d.line([P(L - 30, my), P(L - 6, my)], fill=ICE, width=2 * S); text(L - 40, my, '%d m' % m, 20, ICE, 'mono.ttf', 'rm')
    d.line([P(2040, TOP - 20), P(2040, y)], fill=ICE, width=3 * S); circ(2040, y, 22, fill=AMB, outline=ICE, width=4 * S)
    if t > 5.3: box(2075, y - 45, 2320, y + 45, 14, fill=(8, 11, 18, 220)); text(2197, y - 15, '%d atm' % round(1 + depth / 10), 36, AMB, 'mono.ttf'); text(2197, y + 24, 'pressure', 18, ICE, 'mono.ttf')
    text(2040, 45, 'LAKE NYOS, CUT OPEN', 30, CY, 'mono.ttf'); text(2040, 72, 'dots = dissolved gas', 17, AMB, 'mono.ttf')
    # ---- captions (screen space)
    for a, b, parts in ((.1, 2.2, [('No bubbles. ', ICE), ('Hidden', AMB), (' gas.', ICE)]), (2.3, 4.2, [('Open it, and it ', ICE), ('rushes out', AMB)]), (5.2, 7.2, [('Every ', ICE), ('10 metres', CY), (' adds pressure', ICE)]),
                       (7.3, 9.2, [('Deep water holds ', ICE), ('huge', AMB), (' amounts of gas', ICE)]), (9.4, 12.1, [('The lake was the ', ICE), ('bottle cap', AMB)])):
        if a <= t < b:
            p = cl((t - a) / .2); f = font('head.ttf', 46 * S * (.75 + .25 * p + .12 * math.sin(p * math.pi))); x = W * S / 2 - sum(d.textlength(s, font=f) for s, c in parts) / 2
            for s, c in parts: d.text((x, 662 * S), s, font=f, fill=c, anchor='lm', stroke_width=5 * S, stroke_fill=NAVY); x += d.textlength(s, font=f)
    return im.resize((W, H), Image.LANCZOS)
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 2:
        for s in sys.argv[2:]: frame(float(s)).save('%s/snap_%s.png' % (OUT, s))
    else:
        for i in range(12 * FPS): frame(i / FPS).save('%s/%04d.jpg' % (OUT, i), quality=93)
