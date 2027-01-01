"""Burns the short on-screen lines into the frames. python overlay.py FRAMES OUT"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../BRAINQUAKE_2027/assets/fonts/SpaceGrotesk-Bold.ttf')
LAND = {2: 34, 3: 44, 4: 53, 5: 61, 6: 68, 7: 75, 8: 82, 9: 89, 10: 96, 11: 103, 12: 110, 13: 117, 14: 124}
AMB, ICE = (255, 181, 71), (237, 244, 250)


def lines(f):
    if f < 34: return [('ONE GRAIN.', ICE, 88), ('KEEP DOUBLING IT.', AMB, 88)]
    if f < 148:
        n = max(k for k in LAND if LAND[k] <= f)
        return [('SQUARE %d' % n, ICE, 60), (format(2 ** (n - 1), ','), AMB, 130)]
    if 196 <= f < 230: return [('SQUARE 31', ICE, 70), ('ABOUT ONE FULL TRUCK', AMB, 72), ('1,073,741,824 GRAINS', ICE, 56)]
    return []


for f in range(240):
    im = Image.open(os.path.join(src, 'f%04d.png' % f)).convert('RGBA'); k = im.width / 1080
    items = lines(f)
    if items:
        t = Image.new('RGBA', im.size); sh = Image.new('RGBA', im.size)
        d, ds = ImageDraw.Draw(t), ImageDraw.Draw(sh); y = 230 * k
        for text, col, size in items:
            font = ImageFont.truetype(FONT, round(size * k))
            xy = ((im.width - d.textlength(text, font=font)) / 2, y)
            ds.text(xy, text, font=font, fill=(0, 0, 0, 235), stroke_width=max(1, round(7 * k)), stroke_fill=(0, 0, 0, 235))
            d.text(xy, text, font=font, fill=col + (255,))
            y += size * 1.18 * k
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * k))); im.alpha_composite(t)
    im.convert('RGB').save(os.path.join(out, 'f%04d.png' % f))
