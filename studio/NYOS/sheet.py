"""Contact sheets of the scene pictures.  sheet.py <mids dir> <out prefix>"""
import sys, glob; from PIL import Image, ImageDraw
f = sorted(glob.glob(sys.argv[1] + '/*.jpg'))
for n in range(0, len(f), 36):
    im = Image.new('RGB', (1280, 1620))
    for i, p in enumerate(f[n:n + 36]):
        x, y = (i % 4) * 320, (i // 4) * 180; im.paste(Image.open(p).resize((320, 180)), (x, y)); ImageDraw.Draw(im).text((x + 4, y + 2), str(n + i), fill=(255, 0, 255))
    im.save('%s%d.jpg' % (sys.argv[2], n // 36), quality=85)
