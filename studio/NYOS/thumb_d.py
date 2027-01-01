"""Thumbnail D: gas cloud in the valley at night.  thumb_d.py <hero4.png>"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W, H = 1280, 720
im = Image.open(sys.argv[1]).convert('RGB')
im = im.resize((1472, 828), Image.LANCZOS).crop((40, 60, 40 + W, 60 + H))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.25)
im = Image.blend(im, Image.new('RGB', im.size, (10, 24, 60)), 0.18).convert('RGBA')

# warm windows of a few huts below the cloud
glow = Image.new('RGBA', (W, H)); g = ImageDraw.Draw(glow)
huts = [(800, 610, 1.15), (905, 650, 1.35), (1010, 600, 1.0)]
for x, y, s in huts:
    g.ellipse((x - 60 * s, y - 45 * s, x + 60 * s, y + 55 * s), fill=(255, 170, 40, 100))
im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
d = ImageDraw.Draw(im)
for x, y, s in huts:
    d.polygon([(x - 42 * s, y - 6 * s), (x, y - 40 * s), (x + 42 * s, y - 6 * s)], fill=(92, 62, 30, 255))
    d.rectangle((x - 30 * s, y - 6 * s, x + 30 * s, y + 28 * s), fill=(38, 28, 22, 255))
    d.rectangle((x - 9 * s, y + 2 * s, x + 9 * s, y + 18 * s), fill=(255, 201, 64, 255))

def words(text, x, y, size, col):
    f = ImageFont.truetype(FONT, size)
    d.text((x, y), text, font=f, fill=col, anchor='ra', stroke_width=12, stroke_fill=(3, 8, 20))

sys.path.insert(0, '.')
from kit2d import font
FONT = font('head.ttf', 10).path
words('NO FIRE.', 1245, 40, 140, (240, 246, 250))
words('1,700 DEAD.', 1245, 190, 140, (255, 214, 10))
im.convert('RGB').save('thumbs/thumb-d.jpg', quality=92)
