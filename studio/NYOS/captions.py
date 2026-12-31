"""Caption preview in the BRAINQUAKE style.  captions.py <in dir> <out.jpg>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
F = os.path.dirname(os.path.abspath(__file__)) + '/../SMOKING_FRIEND/assets/fonts/head.ttf'; ICE, AMB, CY = (237, 244, 250), (255, 181, 71), (53, 217, 232)
CAPS = {1: [[('This lake can kill you', ICE)], [('without ', ICE), ('touching', AMB), (' you', ICE)]], 4: [[('The cloud flowed ', ICE), ('downhill', CY)], [('more than ', ICE), ('20 km', AMB)]]}
tiles = []
for n, lines in CAPS.items():
    im = Image.open('%s/hero%d.png' % (sys.argv[1], n)).convert('RGB').resize((960, 540)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, 46)
    try: f.set_variation_by_name('Bold')
    except OSError: pass
    for i, line in enumerate(lines):
        x = 480 - sum(d.textlength(t, font=f) for t, c in line) / 2
        for t, c in line: d.text((x, 395 + 56 * i), t, font=f, fill=c, stroke_width=4, stroke_fill=(8, 11, 18)); x += d.textlength(t, font=f)
    tiles.append(im)
out = Image.new('RGB', (960, 1086)); [out.paste(t, (0, 546 * i)) for i, t in enumerate(tiles)]; out.save(sys.argv[2], quality=92)
