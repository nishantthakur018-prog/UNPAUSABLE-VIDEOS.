"""On-screen lines. python overlay.py FRAMES OUT"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../BRAINQUAKE_2027/assets/fonts/SpaceGrotesk-Bold.ttf')
AMB, ICE, CYAN = (255, 181, 71), (237, 244, 250), (53, 217, 232)


def blocks(f):
    """(top y on a 1080x1920 frame, [(text, colour, size)])"""
    if f < 38: return [(230, [('YOUR PLANE WINDOW', ICE, 82), ('HAS A HOLE', AMB, 112)])]
    if f < 78: return [(230, [('ON PURPOSE.', AMB, 112)] + ([('It is not a crack.', ICE, 60)] if f >= 56 else []))]
    if f < 136:
        b = [(230, [('3 PANES', ICE, 112)])]
        rows = []
        if f >= 94: rows.append(('INNER: stops scratches', ICE, 58))
        if f >= 106: rows.append(('MIDDLE: has the hole', CYAN, 58))
        if f >= 118: rows.append(('OUTER: holds the pressure', AMB, 58))
        return b + ([(1400, rows)] if rows else [])
    if f < 166: return [(230, [('AIR GOES THROUGH', ICE, 82), ('THE HOLE', CYAN, 112)])]
    if f < 196: return [(230, [('SO THE OUTER PANE', ICE, 78), ('TAKES ABOUT 400 KG', AMB, 84)])]
    if f < 222: return [(230, [('THE MIDDLE PANE', ICE, 78), ('STAYS A SPARE', CYAN, 96)]), (1480, [('The hole also stops fog.', ICE, 54)])]
    return []


for f in range(240):
    im = Image.open(os.path.join(src, 'f%04d.png' % f)).convert('RGBA'); k = im.width / 1080
    t = Image.new('RGBA', im.size); sh = Image.new('RGBA', im.size)
    d, ds = ImageDraw.Draw(t), ImageDraw.Draw(sh)
    for top, rows in blocks(f):
        y = top * k
        for text, col, size in rows:
            font = ImageFont.truetype(FONT, round(size * k))
            xy = ((im.width - d.textlength(text, font=font)) / 2, y)
            ds.text(xy, text, font=font, fill=(0, 0, 0, 235), stroke_width=max(1, round(8 * k)), stroke_fill=(0, 0, 0, 235))
            d.text(xy, text, font=font, fill=col + (255,))
            y += size * 1.2 * k
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * k))); im.alpha_composite(t)
    im.convert('RGB').save(os.path.join(out, 'f%04d.png' % f))
