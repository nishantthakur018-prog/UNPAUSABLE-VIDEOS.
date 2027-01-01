"""Small 2D drawing kit for the Lake Nyos film. Everything is drawn in 1280x720 logical units; K scales it to pixels."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = HERE + '/../SMOKING_FRIEND/assets/fonts/'
NAVY, DARK, ICE, AMB, CY, RED, ROCK = (7, 19, 33), (3, 9, 18), (237, 244, 250), (255, 181, 71), (53, 217, 232), (214, 72, 58), (58, 46, 42)
K = float(os.environ.get('K', '1'))
W, H = int(1280 * K), int(720 * K)
cl = lambda v: max(0., min(1., v))
ease = lambda v: cl(v) ** 2 * (3 - 2 * cl(v))
mix = lambda a, b, u: tuple(int(x + (y - x) * cl(u)) for x, y in zip(a, b))
_F = {}


def font(n, s):
    key = (n, max(6, int(s)))
    if key not in _F:
        f = ImageFont.truetype(FD + n, key[1])
        try: f.set_variation_by_name('Bold')
        except Exception: pass
        _F[key] = f
    return _F[key]


class Pen:
    """draws with a slow camera: zoom z around the middle, looking at (cx, cy)"""
    def __init__(self, im, z=1.0, cx=640, cy=360):
        self.im, self.z, self.cx, self.cy = im, z, cx, cy
        self.d = ImageDraw.Draw(im, 'RGBA')

    def p(self, x, y): return ((x - self.cx) * self.z + 640) * K, ((y - self.cy) * self.z + 360) * K
    def s(self, v): return v * self.z * K
    def w(self, v): return max(1, int(round(self.s(v))))

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=2, r=0):
        a, b = self.p(x0, y0), self.p(x1, y1)
        if b[0] < a[0] or b[1] < a[1]: return
        self.d.rounded_rectangle((*a, *b), radius=min(self.s(r), (b[0] - a[0]) / 2, (b[1] - a[1]) / 2), fill=fill, outline=outline, width=self.w(width))

    def circ(self, x, y, r, fill=None, outline=None, width=2, ry=None):
        if r <= 0: return
        a, b = self.p(x, y); q = self.s(r); qy = self.s(r if ry is None else ry)
        self.d.ellipse((a - q, b - qy, a + q, b + qy), fill=fill, outline=outline, width=self.w(width))

    def poly(self, pts, fill=None, outline=None, width=2):
        q = [self.p(*v) for v in pts]
        self.d.polygon(q, fill=fill)
        if outline: self.d.line(q + q[:1], fill=outline, width=self.w(width), joint='curve')

    def line(self, pts, fill, width=2):
        if len(pts) > 1: self.d.line([self.p(*v) for v in pts], fill=fill, width=self.w(width), joint='curve')

    def arrow(self, x0, y0, x1, y1, col, width=8, head=22, u=1.0):
        if u <= 0: return
        x1, y1 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        a = math.atan2(y1 - y0, x1 - x0)
        self.line([(x0, y0), (x1 - head * .7 * math.cos(a), y1 - head * .7 * math.sin(a))], col, width)
        self.poly([(x1, y1), (x1 - head * math.cos(a - .5), y1 - head * math.sin(a - .5)), (x1 - head * math.cos(a + .5), y1 - head * math.sin(a + .5))], fill=col)

    def text(self, x, y, s, size, col=ICE, f='head.ttf', anchor='mm', stroke=None, alpha=1.0):
        if alpha <= 0: return
        sz = self.s(size); a = int(255 * cl(alpha))
        self.d.text(self.p(x, y), s, font=font(f, sz), fill=tuple(col[:3]) + (a,), anchor=anchor,
                    stroke_width=int(sz / 10) if stroke is None else int(self.s(stroke)), stroke_fill=DARK + (a,))

    def mono(self, x, y, s, size, col=ICE, anchor='mm', alpha=1.0):
        self.text(x, y, s, size, col, 'mono.ttf', anchor, alpha=alpha)

    def pop(self, x, y, s, size, col, t, at, f='head.ttf'):
        if t < at: return
        u = cl((t - at) / .25)
        self.text(x, y, s, size * (.7 + .3 * u + .1 * math.sin(u * math.pi)), col, f)


def gradient(top, bot):
    a = np.linspace(0, 1, H)[:, None, None]
    col = np.array(top, float) * (1 - a) + np.array(bot, float) * a
    return Image.fromarray(np.repeat(col, W, 1).astype('uint8'))


_G = {}


def bg(top=NAVY, bot=DARK):
    if (top, bot) not in _G: _G[(top, bot)] = gradient(top, bot)
    return _G[(top, bot)].copy()


RND = random.Random(4)
DOTS = [(RND.random(), RND.random(), RND.random(), RND.random()) for _ in range(1600)]


def dust(p, t, col=CY, n=60, a=55, speed=9):
    for i in range(n):
        x, y, q, r = DOTS[i]
        p.circ(x * 1500 - 110 + 14 * math.sin(t * .5 + i), (y * 800 - t * speed * (1 + q)) % 800 - 40, 1 + q * 1.8, fill=col + (a,))


def bubbles(p, t, x0, x1, y0, y1, n, speed=60, size=(2, 9), col=ICE, a=200, seed=0, fill=False):
    for i in range(n):
        x, y, q, r = DOTS[(i + seed) % len(DOTS)]
        h = max(1.0, y1 - y0); yy = y1 - ((y * h + t * speed * (.5 + q)) % h)
        xx = x0 + x * (x1 - x0) + 5 * math.sin(t * 3 + i)
        rad = size[0] + (size[1] - size[0]) * r
        if fill: p.circ(xx, yy, rad, fill=col + (a,))
        else: p.circ(xx, yy, rad, outline=col + (a,), width=1.6)


def glow(im, x, y, r, col, k=1.0):
    """soft light, in screen (logical) coordinates"""
    r = int(r * K)
    if r < 4: return
    yy, xx = np.mgrid[-r:r, -r:r]
    a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / r, 0, 1) ** 2 * 255 * cl(k)
    m = Image.fromarray(a.astype('uint8'))
    im.paste(col, (int(x * K) - r, int(y * K) - r), m)
