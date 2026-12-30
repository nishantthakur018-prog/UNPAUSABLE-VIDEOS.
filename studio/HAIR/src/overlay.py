"""captions (1-3 words) and white pop-up cards on the animatic frames.  overlay.py <frames> <times.json> <out frames>"""
import sys, os, re, json, glob; from PIL import Image, ImageDraw, ImageFont
IN, T, OUT = sys.argv[1:4]; T = json.load(open(T)); os.makedirs(OUT, exist_ok=True); FD = os.path.dirname(os.path.abspath(__file__)) + '/../../SMOKING_FRIEND/assets/fonts/'
src = open(os.path.dirname(os.path.abspath(__file__)) + '/voice.py').read(); LINES = eval(src[src.index('LINES = [') + 8:src.index("]\nif __name__") + 1])
def font(s):
    f = ImageFont.truetype(FD + 'head.ttf', s)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    return f
# groups of up to 3 words, broken at punctuation
G = []; W = list(T['words'])
for i, line in enumerate(LINES):
    cur = []; wi = [w for w in W if w[3] == i]; k = 0
    for tok in line.split():
        n = len(re.sub(r"[^A-Za-z' ]", ' ', tok).split()); part = wi[k:k + n]; k += n
        if part: cur.append((tok, part[0][1], part[-1][2]))
        if cur and (len(cur) == 3 or len(' '.join(c[0] for c in cur)) > 14 or tok[-1] in '.,?!'): G.append([' '.join(c[0] for c in cur).rstrip('.,'), cur[0][1], cur[-1][2]]); cur = []
    if cur: G.append([' '.join(c[0] for c in cur), cur[0][1], cur[-1][2]])
for a, b in zip(G, G[1:]): a[2] = b[1] if b[1] - a[2] < .5 else a[2] + .25
def pop(age): k = min(1., max(0., age / .22)); return .6 + .4 * k + .22 * __import__('math').sin(k * 3.14159)
shots = [json.load(open(f)) for f in glob.glob(IN + '/S*.json')]
for p in sorted(glob.glob(IN + '/[0-9]*.png')):
    t = int(os.path.basename(p)[:-4]) / int(os.environ.get('FPS', '15')); im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size
    for s in shots:
        if s['t0'] <= t < s['t1']:
            u = (t - s['t0']) / (s['t1'] - s['t0']); on = {}
            for c in s['cards']:
                if u >= c[0]: on[(c[1], c[2])] = c
            for c in on.values():
                age = (u - c[0]) * (s['t1'] - s['t0']); f = font(int(w * .062 * pop(age if t > .3 else .22))); x, y = c[1] * w, c[2] * h; tw = d.textlength(c[3], font=f); tw2 = tw / 2 + w * .035; x = min(max(x, tw2 + 4), w - tw2 - 4)
                d.rounded_rectangle((x - tw2, y - h * .03, x + tw2, y + h * .03), radius=12, fill=(248, 249, 252)); d.text((x, y), c[3], font=f, fill=(14, 18, 28), anchor='mm')
    for g in G:
        if g[1] <= t < g[2]:
            s = int(w * .085 * pop(t - g[1])); f = font(s)
            while d.textlength(g[0], font=f) > w * .86: s -= 2; f = font(s)
            d.text((w / 2, h * .70), g[0], font=f, fill=(255, 255, 255), anchor='mm', stroke_width=max(2, s // 9), stroke_fill=(12, 16, 24))
    im.save(OUT + '/' + os.path.basename(p)[:-4] + '.jpg', quality=95)
print('ok', len(G))
