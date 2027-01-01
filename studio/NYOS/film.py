"""Lake Nyos film: timeline, captions, transitions.
film.py <times.json> stills <out dir> [seconds ...]      pictures to check
film.py <times.json> video <out.mp4> <audio.wav> [fps [a b]]   whole film (or seconds a..b) straight into ffmpeg
Size: env K (1280x720 * K), OUTW = width of the written video. Plates: env PLATES."""
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from kit2d import *
import scenes as S

J = json.load(open(sys.argv[1]))
END = J[-1]['end'] + 4.0
at = lambda i, f=0.0: J[i]['start'] + (J[i]['end'] - J[i]['start']) * f

# (start, transition, scene, settings)
C, X, O, B = 'cut', 'fade', 'circle', 'bubble'
TL = []
def add(i, f, tr, fn, **kw): TL.append((max(0, at(i, f) - (.15 if i else 0)), tr, fn, kw))
# hook
add(0, 0, C, S.bulge, a=20, b=62, z0=1.16, z1=1.04)
add(1, 0, C, S.map_, path=((16, 5, 11), (10.6, 6.3, 170), (10.45, 6.4, 230)), card='AUGUST 1986')
add(1, .55, X, S.valley, sky='night', lamps=True, title='one night')
add(2, 0, C, S.valley, sky='dawn', lamps=False, title='no fire · no flood')
add(2, .62, C, S.lamp, out_at=-.3)
add(3, 0, O, S.bulge, a=40, b=74)
add(3, .24, X, S.co2)
add(3, .5, B, S.map_, path=((14, 4, 22), (29.2, -2, 45), (29.2, -2, 130)), hi=('Rwanda', 'Dem. Rep. Congo'), pins=('LAKE KIVU',), pop=True)
# the night
add(4, 0, X, S.map_, path=((18, 3, 8.2), (12, 6, 45), (10.6, 6.3, 200)))
add(4, .42, O, S.section, title='more than 200 m deep', gauge=False, zoom=1.0, zoom1=1.12)
add(4, .8, X, S.crater, red=0.0)
add(5, 0, X, S.valley, sky='dusk', lamps=True, cattle=True, birds=True)
add(6, 0, X, S.valley, sky='night', sound=True, clock='about 9 p.m.', cattle=True)
add(6, .66, X, S.valley, sky='night', cloud0=0.0, cloud=.55)
add(7, 0, C, S.plate, n=4, z0=1.25, z1=1.0)
add(8, 0, C, S.lamp, out_at=.34)
add(8, .36, X, S.lamp, out_at=-.3, hours=True)
add(8, .74, X, S.valley, sky='night', lamps=False, cloud=.25)
add(9, 0, X, S.valley, sky='dawn', lamps=False)
add(9, .45, X, S.valley, sky='dawn', lamps=False, cattle=False, title='no birds · no insects')
add(10, 0, X, S.valley, sky='dawn', lamps=False, title='the houses stood untouched')
add(10, .5, X, S.question, lines=())
# detectives
add(11, 0, B, S.suspects, focus=1)
add(12, 0, C, S.suspects, focus=0, stamp=('NO',), stamp_at=2.2)
add(13, 0, C, S.suspects, focus=1, stamp=('NO', 'NO SIGN'), stamp_at=1.2)
add(14, 0, C, S.suspects, focus=2, stamp=('NO', 'NO SIGN', ''))
add(14, .45, C, S.suspects, focus=2, stamp=('NO', 'NO SIGN', 'NO LAVA'), stamp_at=.5)
add(15, 0, O, S.crater, red=1.0, red0=0.0)
add(15, .66, X, S.crater, red=1.0, drop=True)
add(16, 0, X, S.crater, red=1.0, wave=True)
add(17, 0, B, S.crater, red=.6, sample=True)
add(17, .7, X, S.section, gas0=0.0, gas=.8, title='loaded with gas')
add(18, 0, C, S.co2)
add(18, .68, X, S.valley, sky='dawn', lamps=False, cloud=.5, title='how?')
# the source
add(19, 0, O, S.section, magma=True, cracks=8.0, zoom=1.0, zoom1=.86, cy=360, cy1=560)
add(19, .55, C, S.section, magma=True, cracks=.01, zoom=.86, zoom1=.95, cy=560, cy1=540, title='gas creeps up through cracks')
add(20, 0, X, S.section, magma=True, cracks=.01, springs=1.0, gas0=.05, gas=.3, zoom=.95, zoom1=1.0, cy=520, cy1=420)
add(21, 0, X, S.section, springs=.01, gas0=.3, gas=.55, title='year after year', sub='no eruption needed')
add(21, .6, X, S.crater, red=0.0)
add(22, 0, X, S.section, leak=True, gas=.45, title='bubbles rise...')
add(22, .55, C, S.question, lines=())
# pressure
add(23, 0, O, S.bottle, title='CLOSED BOTTLE')
add(24, 0, C, S.bottle, opened=.7, title='PRESSURE DROPS')
add(25, 0, B, S.section, gas=.5, title='the water is the cap')
add(25, .28, C, S.section, gas=.5, gauge=True)
add(26, 0, X, S.section, gas0=.5, gas=1.0, zoom=1.25, zoom1=1.45, cy=430, title='litres of gas, not one bubble')
add(27, 0, C, S.bottle, title="THE LAKE IS THE BOTTLE")
add(28, 0, X, S.graph)
add(29, 0, B, S.question, lines=())
# layers
add(30, 0, X, S.section, sun='winter', mixing=True, gas=.25, title='many lakes turn over')
add(30, .55, X, S.section, sun='winter', mixing=True, gas=.12, sub='deep water comes up and lets the gas go', zoom=1.2)
add(31, 0, C, S.bottle, opened=.4, title='OPENED GENTLY, AGAIN AND AGAIN')
add(32, 0, X, S.map_, path=((19, 8, 8.2), (13, 6, 18), (11, 6.2, 60)), card='NO REAL WINTER')
add(32, .4, O, S.section, sun='tropic', layers=1.0, gas=.55)
add(33, 0, X, S.section, sun='tropic', layers=.01, gas0=.55, gas=.85, title='the layers barely touch')
add(33, .5, X, S.section, layers=.01, gas0=.85, gas=1.0, sub='perhaps for centuries', title='it kept building', zoom=1.15)
add(34, 0, X, S.bulge, a=0, b=8, text='it looked peaceful')
add(35, 0, X, S.section, layers=.01, gas=1.0, blob=1.2, title='something pushed it up')
# trigger
add(36, 0, C, S.question, lines=())
add(37, 0, X, S.triggers, focus=0)
add(38, 0, C, S.triggers, focus=1)
add(39, 0, C, S.triggers, focus=2)
add(40, 0, X, S.graph)
add(41, 0, X, S.triggers, focus=-1)
# runaway
add(42, 0, O, S.section, gas=.8, blob=1.0, zoom=1.1)
add(43, 0, C, S.section, gas=.8, blob=.01, zoom=1.35, zoom1=1.5, cy=340, title='rises faster · fizzes more')
add(43, .55, X, S.plate, n=3, z0=1.0, z1=1.3, label='faster still')
add(44, 0, X, S.section, gas=.8, runaway=1)
add(45, 0, X, S.section, gas=.6, runaway=2, title='the bottle opens')
add(46, 0, C, S.plate, n=3, z0=1.35, z1=1.0, label='LIMNIC ERUPTION', sub='limne is Greek for lake')
add(46, .26, C, S.section, gas=.4, runaway=2)
add(46, .55, X, S.crater, red=.9, wave=True)
add(46, .76, X, S.crater, red=1.0, red0=0.0)
add(47, 0, X, S.cloudmap, flow=.15, label='0.3 to 1.6+ million tonnes of gas (estimates)', z0=1.6, z1=1.3)
add(48, 0, X, S.plate, n=4, z0=1.0, z1=1.18, label='why did it not float away?')
# heavy cloud
add(49, 0, C, S.weights)
add(49, .45, X, S.valley, sky='night', lamps=True, cloud0=.1, cloud=1.0)
add(50, 0, X, S.cloudmap, flow0=.1, flow=1.0, speed=True, ring20=True)
add(51, 0, O, S.meter, steps=(0, 1, 2))
add(52, 0, C, S.meter, steps=(0, 1, 2, 3))
add(53, 0, X, S.room)
add(54, 0, X, S.room, high=True)
add(55, 0, X, S.crater, red=1.0)
add(55, .5, X, S.question, lines=())
# warning
add(56, 0, B, S.map_, path=((10.45, 6.0, 190), (10.5, 5.95, 240)), pins=('LAKE NYOS', 'LAKE MONOUN'), link=('LAKE NYOS', 'LAKE MONOUN'), card='AUGUST 1984')
add(57, 0, X, S.valley, sky='night', lamps=True, cloud=.4, title='Lake Monoun')
add(57, .5, X, S.question, lines=())
add(58, 0, X, S.section, springs=.01, gas0=.1, gas=.45, title='the lake was filling again')
add(59, 0, C, S.question, lines=())
# pipes
add(60, 0, O, S.section, gas=.9, pipe=1, title='one long pipe')
add(61, 0, C, S.section, gas=.85, pipe=2, zoom=1.25, zoom1=1.35, cy=300, title='bubbles push the water up')
add(61, .72, X, S.section, gas=.8, pipe=3, zoom=1.0, cy=230, title='the pump can stop')
add(62, 0, X, S.section, gas=.75, pipe=3, runaway=0, zoom=1.15, cy=250, title='the same reaction, in a tube')
add(62, .55, C, S.plate, n=5, z0=1.0, z1=1.16, spray=True, label="runs on the lake's own gas")
add(63, 0, X, S.map_, path=((10.45, 6.0, 230), (10.45, 6.0, 260)), pins=('LAKE NYOS', 'LAKE MONOUN'), card='2001 · 2003')
add(63, .45, X, S.section, gas0=.85, gas=.12, pipe=3, title='most of the gas is gone', cy=290)
add(64, 0, X, S.section, gas=.2, springs=.01, title='still leaking: still watched')
add(65, 0, C, S.question, lines=())
# giant
add(66, 0, B, S.map_, path=((14, 4, 22), (29.2, -2, 45), (29.2, -2, 130)), hi=('Rwanda', 'Dem. Rep. Congo'), pins=('LAKE KIVU',))
add(66, .4, X, S.depth)
add(66, .72, X, S.map_, path=((29.2, -2, 130), (29.2, -2, 190)), hi=('Rwanda', 'Dem. Rep. Congo'), pins=(), pop=True, card='about 2 million people')
add(67, 0, X, S.depth, gases=True)
add(68, 0, X, S.map_, path=((29.2, -2, 150), (29.2, -2, 120)), hi=('Rwanda', 'Dem. Rep. Congo'), pins=(), pop=True, card='not about to explode')
add(68, .42, X, S.depth, gases=True, power=True)
add(69, 0, B, S.section, gas0=.2, gas=1.0, title='a still lake can store a disaster')
add(70, 0, X, S.bulge, a=0, b=40, z0=1.0, z1=1.1)
add(71, 0, X, S.endcard)
TL.sort(key=lambda e: e[0])

# ---------------------------------------------------------------- captions
AMBW = {'kill', 'killed', 'touching', 'gas', 'dioxide', 'carbon', 'pressure', 'bubbles', 'red', 'magma', 'deadly', 'breathe', 'loading', 'runaway', 'heavier', 'methane', 'limit', 'nobody', 'breathing'}
CYW = {'lake', 'water', 'deep', 'nyos', 'kivu', 'monoun', 'cloud', 'pipe', 'fountain', 'height', 'layers', 'bottle'}


def chunks():
    out = []
    for s in J:
        words = s['text'].split(); total = sum(len(w) + 1 for w in words)
        group, done = [], 0
        for i, w in enumerate(words):
            group.append(w); left = len(words) - i - 1
            n = len(' '.join(group))
            if left == 0 or w[-1] in '.?!' or (w[-1] in ',:' and n > 18) or (n > 34 and left > 2):
                dur = s['end'] - s['start']
                a = s['start'] + dur * done / total; done += n + 1; b = s['start'] + dur * min(done, total) / total
                out.append([a, b, group]); group = []
    for x, y in zip(out, out[1:]):
        if y[0] - x[1] < .5: x[1] = y[0]
    return out


CAPS = chunks()


def caption(im, t):
    for a, b, words in CAPS:
        if a <= t < b:
            p = cl((t - a) / .18); size = 44 * (.82 + .18 * p + .06 * math.sin(p * math.pi)) * K
            f = font('head.ttf', size); d = ImageDraw.Draw(im)
            lines = [words]
            if len(' '.join(words)) > 30:
                half = min(range(1, len(words)), key=lambda i: abs(len(' '.join(words[:i])) - len(' '.join(words[i:])))); lines = [words[:half], words[half:]]
            for li, ln in enumerate(lines):
                y = (668 - 56 * (len(lines) - 1 - li)) * K
                x = W / 2 - d.textlength(' '.join(ln), font=f) / 2
                for w in ln:
                    k = w.strip('.,?!:;\'"').lower(); col = AMB if k in AMBW else CY if k in CYW else ICE
                    d.text((x, y), w, font=f, fill=col, anchor='lm', stroke_width=max(2, int(6 * K)), stroke_fill=DARK)
                    x += d.textlength(w + ' ', font=f)
            return


# ---------------------------------------------------------------- frames
def draw(k, t):
    s, tr, fn, kw = TL[k]
    e = TL[k + 1][0] if k + 1 < len(TL) else END
    return fn(t - s, max(.5, e - s), **kw)


TRL = .45


def frame(t):
    k = 0
    while k + 1 < len(TL) and TL[k + 1][0] <= t: k += 1
    s, tr, fn, kw = TL[k]
    im = draw(k, t)
    u = (t - s) / TRL
    if k and tr != C and u < 1:
        a = draw(k - 1, t); u = ease(u)
        if tr == X: im = Image.blend(a, im, u)
        elif tr == O:
            r = (20 + 800 * u * u) * K; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
            im = Image.composite(im, a, m); ImageDraw.Draw(im).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), outline=AMB, width=max(2, int(6 * K)))
        else:
            edge = (840 - 1060 * u) * K; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.rectangle((0, edge + 60 * K, W, max(H + 200, edge + 61 * K)), fill=255)
            for j in range(26):
                x = j * 52 * K; r = (46 + (j * 37) % 60) * K; d.ellipse((x - r, edge + 60 * K - r, x + r, edge + 60 * K + r), fill=255)
            im = Image.composite(im, a, m)
    if TL[k][2] is not S.endcard: caption(im, t)
    if t > END - .6: im = Image.blend(im, frame(0.0), ease((t - (END - .6)) / .6))     # last frame flows into the first
    return im


if __name__ == '__main__':
    mode, out = sys.argv[2], sys.argv[3]
    if mode == 'stills':
        os.makedirs(out, exist_ok=True)
        for s in sys.argv[4:]:
            frame(float(s)).save('%s/%07.2f.jpg' % (out, float(s)), quality=90)
    elif mode == 'mids':      # one picture from every scene
        os.makedirs(out, exist_ok=True)
        for k, (s, tr, fn, kw) in enumerate(TL):
            e = TL[k + 1][0] if k + 1 < len(TL) else END
            frame(s + (e - s) * .7).resize((320, 180)).save('%s/%03d.jpg' % (out, k))
        print(len(TL), 'scenes; longest', round(max(b[0] - a[0] for a, b in zip(TL, TL[1:])), 1), 's')
    else:
        audio = sys.argv[4]; fps = int(sys.argv[5]) if len(sys.argv) > 5 else 30
        t0, t1 = (float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else (0.0, END)
        outw = int(os.environ.get('OUTW', str(W))); outh = outw * 9 // 16
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (outw, outh), '-r', str(fps), '-i', '-']
        if audio != '-': cmd += ['-ss', str(t0), '-i', audio, '-c:a', 'aac', '-b:a', '160k', '-shortest']
        cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', os.environ.get('CRF', '23'), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
        f = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for n in range(int((t1 - t0) * fps)):
            im = frame(t0 + n / fps)
            if im.width != outw: im = im.resize((outw, outh), Image.LANCZOS)
            f.stdin.write(im.tobytes())
            if n % (fps * 30) == 0: print('t', round(t0 + n / fps), 'of', round(t1), flush=True)
        f.stdin.close(); f.wait(); print('VIDEO DONE', out)
