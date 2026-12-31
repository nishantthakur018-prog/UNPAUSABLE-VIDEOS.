"""Captions (1-3 words, no boxes) and small labels.  overlay.py <frames> <times.json> <out>"""
import sys, os, json, glob, re, math; from PIL import Image, ImageDraw, ImageFont
IN, T, OUT = sys.argv[1:4]; T = json.load(open(T)); os.makedirs(OUT, exist_ok=True); D = os.path.dirname(os.path.abspath(__file__)); FD = D + '/../../SMOKING_FRIEND/assets/fonts/'
sys.path.insert(0, D); from voice import LINES
C = json.load(open(IN + '/cuts.json')); CUT = C['cut']
LABEL = ['100 PUSH-UPS', '≈ 5 TONNES  ·  70 KG PERSON', '≈ 70% OF YOUR WEIGHT', 'EVERY DAY?', 'CHEST · TRICEPS · SHOULDERS', 'CORE', 'THEY TIRE', 'SIGNAL  (ILLUSTRATION)', 'REBUILDING', 'NERVES LEARN',
         'EASIER ≠ BIGGER', 'ONE MONTH LATER', 'START · FOOD · SLEEP', 'SAME 100 → SLOWER PROGRESS', 'RECOVERY', 'SHOULDER · ELBOW · WRIST', 'WORK → REST', 'SEND THIS']
def font(f, s):
    x = ImageFont.truetype(FD + f, max(8, s))
    if f == 'head.ttf':
        try: x.set_variation_by_name('Bold')
        except Exception: pass
    return x
G = []
for i, line in enumerate(LINES):
    ws = [w for w in T['words'] if w[3] == i]; k = 0; cur = []
    for tok in line.split():
        n = len(re.sub(r"[^A-Za-z' ]", ' ', tok).split()); part = ws[k:k + n]; k += n
        if part: cur.append((tok, part[0][1], part[-1][2]))
        if cur and (len(cur) == 3 or len(' '.join(c[0] for c in cur)) > 13 or tok[-1] in '.,?!:'): G.append([' '.join(c[0] for c in cur).rstrip('.,:'), cur[0][1], cur[-1][2]]); cur = []
    if cur: G.append([' '.join(c[0] for c in cur), cur[0][1], cur[-1][2]])
for a, b in zip(G, G[1:]): a[2] = b[1] if b[1] - a[2] < .5 else a[2] + .25
def pop(a): k = min(1., max(0., a / .2)); return .7 + .3 * k + .15 * math.sin(k * math.pi)
for p in sorted(glob.glob(IN + '/[0-9]*.png')):
    t = int(os.path.basename(p)[:-4]) / C['fps']; im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size
    n = max(i for i in range(18) if t >= CUT[i] - 1e-6); txt = LABEL[n]; big = n in (1, 10); s = int(w * (.062 if big else .038) * pop(t - CUT[n] + (.2 if n == 0 else 0))); f = font('mono.ttf', s)
    while d.textlength(txt, font=f) > w * .88: s -= 1; f = font('mono.ttf', s)
    d.text((w / 2, h * .13), txt, font=f, fill=(255, 181, 71) if n in (1, 10, 14) else (53, 217, 232), anchor='mm', stroke_width=max(2, s // 8), stroke_fill=(8, 11, 18))
    for g in G:
        if g[1] <= t < g[2]:
            s = int(w * .085 * pop(t - g[1])); f = font('head.ttf', s)
            while d.textlength(g[0], font=f) > w * .86: s -= 2; f = font('head.ttf', s)
            d.text((w / 2, h * .72), g[0], font=f, fill=(237, 244, 250), anchor='mm', stroke_width=max(2, s // 9), stroke_fill=(8, 11, 18))
    im.save(OUT + '/' + os.path.basename(p)[:-4] + '.jpg', quality=93)
print('captions', len(G))
