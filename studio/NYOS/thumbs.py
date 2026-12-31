"""Three 1280x720 thumbnails from clean film frames.  PLATES=<dir> K=1 thumbs.py <out dir>"""
import sys, os
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFilter
from kit2d import *
import scenes as S


def words(im, lines, x, y, size, anchor='lm'):
    d = ImageDraw.Draw(im); f = font('head.ttf', size * K)
    for i, (s, col) in enumerate(lines):
        d.text((x * K, (y + i * size * 1.02) * K), s, font=f, fill=col, anchor=anchor, stroke_width=int(11 * K), stroke_fill=DARK)


def cloud(im):      # pale gas pouring over the near rim
    layer = Image.new('RGBA', (W, H)); p = Pen(layer)
    for i in range(420):
        a, b, q, r = DOTS[i]; u = a
        p.circ(800 + 520 * u ** 1.3 + (b - .5) * (60 + 230 * u), 420 + 300 * u + (q - .5) * (30 + 110 * u), 14 + 44 * r * (.4 + u), fill=(222, 238, 246, 38))
    im.paste(layer, (0, 0), layer.filter(ImageFilter.GaussianBlur(6 * K)))


Y = (255, 214, 10)
os.makedirs(OUT, exist_ok=True)
a = S.bulge(3, 4, a=45, b=60); cloud(a); words(a, [('IT WAS', ICE), ('INVISIBLE', Y)], 50, 110, 150)
b = S.section(3, 6, gas=1.0, zoom=1.2, zoom1=1.2, cy=330); words(b, [('LOADED', ICE), ('LAKE', Y)], 640, 120, 160, 'mm')
c = S.crater(3, 6, red=1.0, red0=1.0); words(c, [('WHY IS IT', ICE), ('RED?', Y)], 640, 90, 140, 'mm')
for n, im in zip('abc', (a, b, c)): im.resize((1280, 720), Image.LANCZOS).save('%s/thumb-%s.jpg' % (OUT, n), quality=92)
