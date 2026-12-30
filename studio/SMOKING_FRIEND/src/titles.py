"""Puts everything together on top of the 3D pictures: glowing chest window, blood dive, headlines, labels, captions.
titles.py <3d frames> <xray frames> <out.mp4> <width> [audio.wav]   |  titles.py <3d> <xray> <folder> <width> stills t,t"""
import sys, os, json, subprocess, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter; from functools import lru_cache; from multiprocessing import Pool
H_ = os.path.dirname(os.path.abspath(__file__)); D3, DX, OUT, WD = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); K = WD / 1080; HT = round(1920 * K); J = json.load(open(H_ + '/../audio/times.json')); L, W, WORDS = J['line'], J['word'], J['words']; NF = round(J['end'] * 30)
CY, VI, AM, IC, NV = (53, 217, 232), (134, 103, 255), (255, 181, 71), (237, 244, 250), (8, 11, 18)
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a)))); eo = lambda a, b, x: 1 - (1 - min(1, max(0, (x - a) / (b - a)))) ** 3
def back(a, d, x): q = min(1, max(0, (x - a) / d)) - 1; return 1 + 2.4 * q ** 3 + 1.4 * q * q
wt = lambda w, l, n=0: [x[1] for x in WORDS if x[0].lower() == w and x[3] == l][n]
PL = L[2][0] - .35; CUT = [W['what'] - .16, L[3][0] - .15, L[4][0] - .20, W['causing'] - .06, W['and_racing'] - .06, L[5][0] - .30, L[7][0] - .22, L[8][0] - .15, L[9][0] - .20, L[10][0] - .22]
@lru_cache(64)
def font(n, s, w):
    f = ImageFont.truetype(H_ + '/../assets/fonts/%s.ttf' % n, max(4, round(s * K)))
    try:
        ax = f.get_variation_axes(); f.set_variation_by_axes([w if b'eight' in (a['name'] if isinstance(a['name'], bytes) else a['name'].encode()) else a['default'] for a in ax])
    except OSError: pass
    return f
@lru_cache(512)
def word(t, n, s, w, col, sh=1):
    """one word as an RGBA picture with a soft dark shadow, so it reads on any background"""
    f = font(n, s, w); b = f.getbbox(t); p = round(26 * K); w_, h_ = b[2] - b[0], sum(f.getmetrics()); im = Image.new('RGBA', (w_ + 2 * p, h_ + 2 * p)); a = Image.new('L', im.size); ImageDraw.Draw(a).text((p - b[0], p), t, font=f, fill=255, stroke_width=max(1, round(1.7 * K)) if n == 'inter' else 0); k = Image.new('RGBA', im.size, (*NV, 0))
    if sh: o = a.filter(ImageFilter.MaxFilter(2 * max(1, round(3 * K)) + 1)); g = a.filter(ImageFilter.GaussianBlur(9 * K)); m = np.maximum(np.asarray(o, 'f4') * .80, np.clip(np.asarray(g, 'f4') * 1.5, 0, 200)); k.putalpha(Image.fromarray(m.astype('u1')))
    c = Image.new('RGBA', im.size, (*col, 0)); c.putalpha(a); return Image.alpha_composite(k, c), w_, h_, p
def paste(im, spr, cx, cy, sc=1., al=1., rot=0):
    if al <= .01 or sc <= .02: return
    if abs(sc - 1) > .004: spr = spr.resize((max(1, round(spr.width * sc)), max(1, round(spr.height * sc))), Image.LANCZOS)
    if rot: spr = spr.rotate(rot, Image.BICUBIC, expand=True)
    if al < .99: spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * al)))
    im.alpha_composite(spr, (max(-spr.width + 1, round(cx - spr.width / 2)), max(0, round(cy - spr.height / 2)))) if cx - spr.width / 2 >= 0 else im.alpha_composite(spr.crop((round(spr.width / 2 - cx), 0, spr.width, spr.height)), (0, max(0, round(cy - spr.height / 2))))
def line(im, txt, y, t, t0, t1, s=100, n='head', w=700, col=IC, hot={}, stag=.05, ls=0):
    """headline: words pop in one after the other. hot = {word: colour}. y in 1080 units"""
    if t < t0 or t > t1 + .2: return
    ws = txt.split(); G = s * .26 * K; sp = [word(x, n, s, w, hot.get(x, col)) for x in ws]; tot = sum(a[1] for a in sp) + G * (len(ws) - 1); x = WD / 2 - tot / 2; out = 1 - ss(t1, t1 + .16, t)
    for i, a in enumerate(sp): q = back(t0 + i * stag, .30, t); al = ss(t0 + i * stag, t0 + i * stag + .08, t) * out; paste(im, a[0], x + a[1] / 2, y * K + (1 - q) * 26 * K, .82 + .18 * q, al); x += a[1] + G
def tag(im, txt, p, dx, dy, t, t0, t1, col=CY):
    """small label with a thin line to the real 3D point p (0..1 screen, y up)"""
    if not p or t < t0 or t > t1 + .2: return
    q = eo(t0, t0 + .35, t); al = ss(t0, t0 + .1, t) * (1 - ss(t1, t1 + .15, t)); x, y = p[0] * WD, (1 - p[1]) * HT; ex, ey = x + dx * K * q, y + dy * K * q; o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o); c = (*col, int(255 * al)); d.line([(x, y), (ex, ey)], fill=c, width=max(1, round(3.4 * K))); r = 8 * K; d.ellipse([x - r, y - r, x + r, y + r], fill=c); im.alpha_composite(o)
    a = word(txt, 'mono', 42, 600, col); sx = 1 if dx > 0 else -1; cx = ex + sx * (a[1] / 2 + 12 * K); cx = min(max(cx, a[1] / 2 + 40 * K), WD - a[1] / 2 - 40 * K); paste(im, a[0], cx, ey, 1, al * ss(t0 + .12, t0 + .3, t))
def dot(im, x, y, col, txt, t, t0, t1):
    if t < t0 or t > t1 + .2: return
    al = ss(t0, t0 + .2, t) * (1 - ss(t1, t1 + .15, t)); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o); r = 15 * K; d.ellipse([x * K - r, y * K - r, x * K + r, y * K + r], fill=(*col, int(255 * al)), outline=(*NV, int(255 * al)), width=2); im.alpha_composite(o); a = word(txt, 'mono', 40, 600, IC); paste(im, a[0], (x + 34) * K + a[1] / 2, y * K, 1, al)
@lru_cache(4)
def triangle(s, col):
    S = 4; n = round(s * K) * S; p = n // 6; im = Image.new('RGBA', (n + 2 * p, n + 2 * p)); d = ImageDraw.Draw(im); c = im.width / 2; h = n * .87; y0 = p + n * .06; P = [(c, y0), (c + n / 2, y0 + h), (c - n / 2, y0 + h)]; r = n * .075
    def rnd(P, r, f): d.polygon(P, fill=f); [d.ellipse([x - r, y - r, x + r, y + r], fill=f) for x, y in P]; [d.line([P[i], P[(i + 1) % 3]], fill=f, width=int(2 * r)) for i in range(3)]
    q = lambda k: [(c + (x - c) * k, y0 + h * .64 + (y - y0 - h * .64) * k) for x, y in P]; rnd(q(.84), r * 1.5, (*NV, 235)); rnd(q(.80), r, (*col, 255)); d.rounded_rectangle([c - n * .045, y0 + h * .33, c + n * .045, y0 + h * .66], n * .045, fill=(*NV, 255)); d.ellipse([c - n * .052, y0 + h * .73, c + n * .052, y0 + h * .73 + n * .104], fill=(*NV, 255)); return im.resize((im.width // S, im.height // S), Image.LANCZOS)
# ---------- captions: short groups, every word pops when it is spoken ----------
TXT = {0: "Your friend thinks | 100 cigarettes | won't be a big deal.", 1: "His body has | a very different opinion.", 2: "Imagine he actually | tried to smoke them | in one sitting. | What would happen | inside his body?", 3: "First, his body | would face a huge | exposure to toxic | smoke and nicotine. | And his lungs | definitely aren't | impressed.",
       4: "Nicotine can | overstimulate | his nervous system, | causing nausea, | dizziness, | and a racing | heartbeat.", 5: "But nicotine | isn't the only thing | entering his body.", 6: "Something in that smoke | can actually interfere | with how your blood | carries oxygen.", 7: "Carbon monoxide | can bind to | hemoglobin | in his blood, | making it harder | to carry oxygen.",
       8: "And that's not even | the full story. | Tobacco smoke | contains thousands | of chemicals, | including many that | can cause cancer.", 9: "So if your friend | thinks this is | a good idea, | remind him: | your body is not | a laboratory | experiment.", 10: "Don't start smoking. | If you already smoke, | getting help to quit | is worth it. | Send this to | that one friend."}
HOT = {k: AM for k in ('100', 'nicotine.', 'nicotine', 'Nicotine', 'toxic', 'smoke', 'nausea,', 'dizziness,', 'heartbeat.', 'Carbon', 'monoxide', 'cancer.', 'chemicals,', 'thousands')} | {k: CY for k in ('oxygen.', 'blood', 'different', 'quit', 'opinion.', 'help', 'friend.', "aren't", 'impressed.', 'inside')}; HOT_NOT = {(2, 'smoke'), (10, 'smoke,')}
def groups():
    G = []
    for l, s in TXT.items():
        w = [x for x in WORDS if x[3] == l]; i = 0
        for g in s.split('|'):
            it = []
            for x in g.split(): it.append((x, w[i][1], w[i][2])); i += 2 if x == '100' else 1
            G.append([it, it[0][1], it[-1][2]])
        assert i == len(w), (l, i, len(w))
    for a, b in zip(G, G[1:]): a[2] = min(a[2] + .35, b[1] - .03)
    G[-1][2] += .5; return [(g, a - .04, b, l) for (g, a, b), l in zip(G, [l for l, s in TXT.items() for _ in s.split('|')])]
GR = groups()
def captions(im, t):
    for g, a, b, l in GR:
        if a <= t < b:
            s = 82; sp = [word(x, 'inter', s, 800, HOT.get(x, IC) if (l, x) not in HOT_NOT else IC) for x, _, _ in g]; G = 20 * K; tot = sum(q[1] for q in sp) + G * (len(sp) - 1); f = min(1, 940 * K / tot); x = WD / 2 - tot * f / 2
            for (tx, u, v), q in zip(g, sp): k = back(u - .04, .20, t); on = ss(u - .05, u + .03, t); paste(im, q[0], x + q[1] * f / 2, (900 if W['including'] - .1 < t < CUT[8] else 1475) * K + (1 - k) * 18 * K, f * (.80 + .20 * k), on); x += (q[1] + G) * f
            return
# ---------- the picture under the text ----------
def load(d, f, k=2):
    f = min(max(f, 0), NF - 1)
    for g in (f, f - 1, f - 2, f + 1): 
        p = '%s/%05d.png' % (d, g)
        if g >= 0 and os.path.exists(p): im = cv2.imread(p); return (im if im.shape[1] == WD else cv2.resize(im, (WD, HT), interpolation=cv2.INTER_CUBIC)), (json.load(open(p[:-4] + '.json')) if os.path.exists(p[:-4] + '.json') else {})
    return np.zeros((HT, WD, 3), 'u1'), {}
YY, XX = np.mgrid[0:HT, 0:WD].astype('f4'); VG = 1 - .30 * np.clip((((XX / WD - .5) / .80) ** 2 + ((YY / HT - .5) / .72) ** 2), 0, 1)[..., None] ** 1.6
def zoom(im, k, bl, cy=.47):
    o = 0; n = 7
    for i in range(n): z = k * (1 + bl * i / n); M = cv2.getRotationMatrix2D((WD / 2, HT * cy), 0, z); o = o + cv2.warpAffine(im, M, (WD, HT), borderMode=cv2.BORDER_REFLECT)
    return o / n
def base(f):
    t = f / 30; im, mk = load(D3, f); im = im.astype('f4'); a = W['his']; b = PL
    if a - .05 < t < b:                      # the chest lights up from inside and becomes a window
        x, _ = load(DX, f); p = mk.get('chest', [.5, .4]); cx, cy = p[0] * WD, (1 - p[1]) * HT; ph = ((t - a) * 1.6) % 1; pl = math.exp(-(ph / .1) ** 2); r = WD * (.225 * back(a + .02, .5, t) + .012 * pl); dx, dy = XX - cx, (YY - cy) * .86; an = np.arctan2(dy, dx); d = np.sqrt(dx * dx + dy * dy) - r * (1 + .035 * np.sin(an * 3 + t * 3) + .025 * np.sin(an * 5 - t * 4)); k = WD * .03
        m = np.clip(.5 - d / k, 0, 1)[..., None]; g = np.exp(-(np.maximum(d, 0) / (WD * .10)) ** 1.0)[..., None] * (.55 + .35 * pl) * ss(a - .05, a + .15, t); rim = np.exp(-(d / (WD * .009)) ** 2)[..., None]; im = im * (1 - m) + x.astype('f4') * m; im += (g * (1 - m) * .50 + rim * .85) * np.array(CY[::-1], 'f4')
    for c, s in ((CUT[0], 1), (CUT[5], 1), (CUT[6], 1)):    # dive into the heart / into the red cell
        if c - .26 < t < c: q = ss(c - .26, c, t); im = zoom(im, 1 + 1.1 * q * q, .35 * q, .64 if c == CUT[0] else .47)
        elif c <= t < c + .24: q = 1 - eo(c, c + .24, t); im = zoom(im, 1 + .35 * q, .30 * q)
    dk = 1 - .34 * ss(L[5][1] - .1, L[5][1] + .3, t) * (1 - ss(L[6][0] - .1, L[6][0] + .4, t)); im *= VG * dk
    bl = cv2.GaussianBlur(cv2.resize(np.maximum(im - 175, 0), (WD // 4, HT // 4), interpolation=cv2.INTER_AREA), (0, 0), WD * .010); im += .55 * cv2.resize(bl, (WD, HT)); im += np.random.default_rng(f).normal(0, 2.0, (HT, WD, 1)).astype('f4'); return np.clip(im, 0, 255).astype('u1'), mk, t
def frame(f):
    b, mk, t = base(f); im = Image.fromarray(b[..., ::-1]).convert('RGBA'); U = lambda *a, **k: line(im, *a, t, **k)
    HL = lambda x, y, a, b_, **k: line(im, x, y, t, a, b_, **k)
    e0 = W['his'] - .12; HL('100 CIGARETTES?!', 165, -1, e0, s=106, hot={'100': AM, 'CIGARETTES?!': IC}); HL('"IT\'S NO BIG DEAL"', 268, -1, e0, s=46, n='mono', w=600, col=IC)
    if 1.35 < t < e0 + .2: paste(im, triangle(150, AM), 930 * K, 330 * K, back(1.35, .3, t) * (1 + .05 * math.sin(t * 9)), 1 - ss(e0, e0 + .15, t), 8)
    # inside
    HL('ALL 100. IN ONE SITTING.', 165, PL + .55, CUT[0] - .28, s=76, hot={'100.': AM}); a = CUT[0]; HL('WHAT HAPPENS INSIDE', 165, a + .1, CUT[1] - .22, s=84); HL('YOUR BODY?', 262, a + .3, CUT[1] - .22, s=104, col=CY)
    for n, p, dx, dy, d_ in (('WINDPIPE', 'pipe', 250, -40, .6), ('LUNGS', 'lung', -60, 205, .85), ('HEART', 'heart', 215, -150, 1.1)): tag(im, n, mk.get(p) if a < t < CUT[1] else None, dx, dy, t, a + d_, CUT[1] - .22)
    HL('TOXIC SMOKE', 165, wt('toxic', 3) - .1, W['and_lungs'] - .12, s=112, hot={'TOXIC': AM}); HL('+ NICOTINE EXPOSURE', 270, wt('nicotine', 3) - .1, W['and_lungs'] - .12, s=66, col=AM)
    HL('NOT IMPRESSED.', 180, wt('definitely', 3), CUT[2] - .2, s=104, col=IC)
    # nicotine
    a = CUT[2]; HL('NICOTINE POISONING', 165, a + .35, CUT[3] - .06, s=92, col=VI if 0 else (190, 170, 255)); HL('TOO MANY SIGNALS', 258, wt('overstimulate', 4), CUT[3] - .06, s=46, n='mono', w=600)
    if CUT[2] < t < CUT[3]: tag(im, 'BRAIN', mk.get('brain'), -270, 70, t, a + .8, CUT[3] - .1, (190, 170, 255)); tag(im, 'NERVES', mk.get('nerve'), 90, -170, t, a + 1.2, CUT[3] - .1, (190, 170, 255))
    HL('NAUSEA', 1130, wt('nausea', 4) - .06, CUT[4] - .06, s=112, col=AM); HL('DIZZINESS', 1245, W['dizzi'] - .06, CUT[4] - .06, s=112, col=IC)
    a = CUT[4]; HL('RACING HEARTBEAT', 165, wt('racing', 4) - .1, CUT[5] - .28, s=94, hot={'RACING': AM})
    if a < t < CUT[5]:                       # pulse line
        o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o); x = np.linspace(0, 1, 220); u = (x * 2.6 - (t - a) * 2.5) % 1; y = .10 * np.exp(-((u - .25) / .03) ** 2) - np.exp(-((u - .40) / .014) ** 2) + .30 * np.exp(-((u - .44) / .014) ** 2) - .18 * np.exp(-((u - .62) / .04) ** 2); al = ss(a, a + .15, t) * (1 - ss(CUT[5] - .3, CUT[5] - .1, t)); P = [((90 + 900 * p) * K, (1250 + 95 * q) * K) for p, q in zip(x, y)]; d.line(P, fill=(*AM, int(80 * al)), width=round(16 * K), joint='curve'); d.line(P, fill=(*AM, int(255 * al)), width=round(6 * K), joint='curve'); im.alpha_composite(o)
    # the other thing
    a = CUT[5]; HL("AND THERE'S", 165, W['only'] - .05, L[6][0] - .15, s=84); HL('SOMETHING ELSE...', 262, W['only'] + .2, L[6][0] - .15, s=104, col=AM)
    if CUT[5] < t < CUT[6] and mk.get('co') and mk['co'][1] < 1.1: q_ = W['only'] + .8; paste(im, word('?', 'head', 210, 700, AM)[0], min(max(mk['co'][0], .2), .8) * WD, (1 - mk['co'][1]) * HT - 300 * K, back(q_, .35, t) * (1 + .03 * math.sin(t * 4)), ss(q_, q_ + .1, t) * (1 - ss(CUT[6] - .3, CUT[6] - .15, t)))
    HL('LESS ROOM FOR OXYGEN?', 180, W['interfere'], CUT[6] - .3, s=80, hot={'OXYGEN?': CY}); dot(im, 90, 1270, CY, 'OXYGEN', t, L[6][0], CUT[6] - .3)
    a = CUT[6]; HL('CARBON MONOXIDE', 165, a + .15, CUT[7] - .16, s=100, col=AM); HL('LESS OXYGEN TRANSPORT', 268, W['harder'] - .05, CUT[7] - .16, s=66, col=CY); dot(im, 80, 352, CY, 'OXYGEN', t, a + .4, CUT[7] - .16); dot(im, 80, 412, AM, 'CARBON MONOXIDE', t, a + .6, CUT[7] - .16)
    if a < t < CUT[7] and mk.get('s1'): tag(im, 'HEMOGLOBIN', [mk['s1'][0] + .04, mk['s1'][1] + .06], 30, -165, t, wt('hemoglobin', 7) - .1, CUT[7] - .16, IC); line(im, 'SIMPLIFIED MODEL', 1580, t, a + .4, CUT[7] - .16, s=32, n='mono', w=500, col=(150, 165, 180))
    # chemicals
    a = wt('contains', 8); q = W['including']; HL('THOUSANDS', 165, a, q - .22, s=122, col=IC); HL('OF CHEMICALS', 278, a + .2, q - .22, s=92, col=IC); HL('MANY CAN CAUSE CANCER', 150, q, CUT[8] - .16, s=80, hot={'CANCER': (255, 96, 66)})
    if q < t < CUT[8]:
        for n, k_, d_ in (('HEALTHY', 'good', .2), ('AFTER YEARS OF SMOKING', 'bad', .55)):
            p = mk.get(k_)
            if p: y = (1 - p[1]) * 1920; line(im, n, y + 238, t, q + d_, CUT[8] - .16, s=42, n='mono', w=600, col=CY if k_ == 'good' else AM)
        line(im, 'RISK GROWS WITH REPEATED SMOKING', 238, t, q + .9, CUT[8] - .16, s=40, n='mono', w=600, col=IC)
    # message
    a = W['your_body']; b_ = CUT[9] - .12
    if a - .1 < t < b_ + .2: paste(im, triangle(210, AM), WD / 2, 990 * K, back(a - .08, .34, t), 1 - ss(b_, b_ + .16, t))
    HL('YOUR BODY IS', 1160, a, b_, s=100); HL('NOT A TEST LAB.', 1270, a + .45, b_, s=100, col=AM)
    a = L[10][0]; b_ = W['send'] - .14; q = W['if_you']; HL("SMOKING ISN'T", 1010, a - .1, q - .16, s=92); HL('HARMLESS.', 1112, a + .1, q - .16, s=112, col=AM); HL("DON'T START.", 1010, q, b_, s=100); HL('GET HELP TO QUIT.', 1118, wt('getting', 10) - .1, b_, s=92, col=CY); HL('FREE IN GERMANY: 0800 8 31 31 31', 1206, wt('help', 10), b_, s=38, n='mono', w=600)
    e = J['end']; HL('SEND THIS TO', 1050, W['send'] - .02, e - .30, s=96); HL('THAT ONE FRIEND', 1154, W['send'] + .3, e - .30, s=96, col=AM); HL('@BRAINQUAKE3D', 1240, W['send'] + .7, e - .30, s=40, n='mono', w=600, col=CY)
    captions(im, t); return np.asarray(im.convert('RGB'))
if __name__ == '__main__':
    cv2.setNumThreads(1); o = sys.argv[5] if len(sys.argv) > 5 else None
    if o == 'stills':
        os.makedirs(OUT, exist_ok=True)
        for x in sys.argv[6].split(','): Image.fromarray(frame(min(NF - 1, round(float(x) * 30)))).save('%s/%05.1f.png' % (OUT, float(x)))
        sys.exit()
    c = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{WD}x{HT}', '-r', '30', '-i', '-'] + (['-i', o] if o else []) + ['-c:v', 'libx264', '-preset', 'medium', '-crf', os.environ.get('CRF', '17'), '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709'] + (['-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if o else []) + ['-t', '%.3f' % (NF / 30), '-movflags', '+faststart', OUT]
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    with Pool(4) as P:
        for x in P.imap(frame, range(NF), 6): p.stdin.write(x.tobytes())
    p.stdin.close(); sys.exit(p.wait())
