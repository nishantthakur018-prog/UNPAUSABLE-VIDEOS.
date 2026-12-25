# mix.py <info.json> [out.wav]: narration + an original retro sci-fi score + effects, all placed from the film's own event list
import numpy as np, soundfile as sf, json, sys, os
from scipy.signal import butter, sosfilt, oaconvolve
from scipy.ndimage import maximum_filter1d, uniform_filter1d
H = os.path.dirname(os.path.abspath(__file__)); BANK = H + '/../WOW_SIGNAL/audio/bank/'; SR = 48000
I = json.load(open(sys.argv[1])); CU = json.load(open(H + '/film/cues.json')); DUR = CU['dur']; N = int((DUR + .01) * SR); OUT = sys.argv[2] if len(sys.argv) > 2 else H + '/audio/mix.wav'
rng = np.random.default_rng(1977); F32 = np.float32
f = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda d: np.arange(int(d * SR)) / SR
flt = lambda x, c, b='low', o=2: sosfilt(butter(o, c, b, fs=SR, output='sos'), x, axis=0)
lp = lambda x, c: flt(x, c); hp = lambda x, c: flt(x, c, 'high'); bp = lambda x, a, b: flt(x, [a, b], 'band')
noise = lambda d: rng.normal(size=int(d * SR)); saw = lambda ph: 2 * (ph % 1) - 1
env = lambda t, d, a=.005, r=.03: np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
class Bus:
    def __init__(s): s.d = np.zeros((N, 2), F32); s.w = np.zeros((N, 2), F32)
    def put(s, x, t, g=1., pan=0., wet=0.):
        p = int(t * SR)
        if p < 0: x = x[-p:]; p = 0
        if p >= N or not len(x): return
        x = x[:N - p]; y = (np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.41 if x.ndim == 1 else x) * g
        s.d[p:p + len(y)] += y
        if wet: s.w[p:p + len(y)] += y * wet
M, X = Bus(), Bus()
# ------------------------------------------------------------------ instruments
memo = {}
def m1(fn):
    def g(*a):
        k = (fn.__name__,) + a
        if k not in memo: memo[k] = fn(*a)
        return memo[k]
    return g
@m1
def kick(soft=0): t = T(.3); return np.sin(2 * np.pi * (46 * t + 100 * .028 * (1 - np.exp(-t / .028)))) * np.exp(-t / (.08 if soft else .11))
@m1
def brush(k): t = T(.16); return bp(noise(.16), 2500, 9000) * np.exp(-t / .045) * np.minimum(1, t / .012) * .35
@m1
def hat(k): t = T(.09); return hp(noise(.09), 7800) * np.exp(-t / .018) * .3
@m1
def snap(k): t = T(.14); return bp(noise(.14), 1300, 3600) * np.exp(-t / .016) * .9
@m1
def shaker(k): t = T(.1); return hp(noise(.1), 5500) * np.exp(-((t - .03) / .02) ** 2) * .22
@m1
def tk(h): t = T(.05); return np.sin(2 * np.pi * h * t) * np.exp(-t / .006)
@m1
def dbass(m, d): t = T(d + .1); x = np.sin(2 * np.pi * f(m) * t) + .5 * np.sin(4 * np.pi * f(m) * t) * np.exp(-t / .25) + .25 * np.sin(6 * np.pi * f(m) * t) * np.exp(-t / .1); return np.tanh(x * 1.1) * np.exp(-t / .55) * env(t, d + .1, .006, .08) * .5
@m1
def synb(m, d): t = T(d); x = saw(f(m) * t) + .7 * saw(f(m) * 1.004 * t + .3) + .6 * np.sin(np.pi * f(m) * t); return np.tanh(1.2 * (lp(x, 340) + lp(x, 1300) * np.exp(-t / .13) * .6)) * env(t, d, .004, .02) * .42
@m1
def vibe(m): t = T(2.4); q = f(m); return (np.sin(2 * np.pi * q * t) * np.exp(-t / .9) + .28 * np.sin(2 * np.pi * 4 * q * t) * np.exp(-t / .16) + .1 * np.sin(2 * np.pi * 10 * q * t) * np.exp(-t / .03)) * (1 + .18 * np.sin(2 * np.pi * 5.4 * t)) * env(t, 2.4, .002, .3) * .3
@m1
def rho(m): t = T(2.6); q = f(m); return np.sin(2 * np.pi * q * t + 1.6 * np.exp(-t / .35) * np.sin(2 * np.pi * q * t) + .5 * np.exp(-t / .05) * np.sin(2 * np.pi * 14 * q * t)) * np.exp(-t / .95) * env(t, 2.6, .003, .3) * .22
@m1
def pad(ms, d):
    t = T(d); x = np.zeros(len(t)); w = np.sin(2 * np.pi * 4.6 * t) * .0025
    for m in ms:
        for q in (-.005, 0, .005): x += saw(f(m) * (1 + q) * t + w * f(m) / 9 + rng.random())
    c = lp(x, 900) * .75 + lp(hp(x, 700), 2600) * .22; return c * env(t, d, min(.7, d / 3), min(.8, d / 3)) * .055
@m1
def strs(ms, d): t = T(d); w = np.sin(2 * np.pi * 5.3 * t) * .003; x = sum(saw(f(m) * (1 + q) * t + w * f(m) / 12 + rng.random()) for m in ms for q in (-.004, .004)); return hp(lp(x, 2600), 200) * env(t, d, .12, .3) * .07
def ther(notes, t0, g=1., port=.035):  # one voice that slides between notes
    d = sum(n[1] for n in notes) + .5; t = T(d); tg = np.concatenate([np.full(int(n[1] * SR), n[0], float) for n in notes] + [np.full(len(t), notes[-1][0], float)])[:len(t)]
    k = np.exp(-np.arange(SR // 4) / (SR * port)); m = oaconvolve(np.r_[np.full(SR // 4, tg[0]), tg], k / k.sum())[SR // 4:SR // 4 + len(t)] + .2 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t / .3)
    ph = np.cumsum(f(m)) / SR; x = np.sin(2 * np.pi * ph) + .2 * np.sin(4 * np.pi * ph) + .05 * np.sin(6 * np.pi * ph); M.put(x * env(t, d, .07, .45) * .14 * g, t0, 1, .12, .9)
def riser(d, g=1.): t = T(d); u = t / d; n = noise(d); return (lp(n, 900) * (1 - u) + hp(n, 1500) * u) * u ** 2.2 * .3 * g
def orch(t, ms, g=1.): x = T(2.4); M.put(np.sin(2 * np.pi * (38 * x + 3.2 * (1 - np.exp(-x / .06)))) * np.exp(-x / .5), t, .8 * g); M.put(strs(tuple(ms), 1.6) * np.exp(-T(1.6) / .55) * 2.1, t, g, 0, .6); M.put(lp(noise(1.2), 4200) * np.exp(-T(1.2) / .14) * .3, t, g, 0, .7)
# ------------------------------------------------------------------ the score
SH = {s['id']: s['a'] for s in I['shots']}; HUSH = [(e['t'] - .25, e['t'] + (e.get('d') or 1.4)) for e in I['ev'] if e['s'] == 'hush']
MOT = [62, 65, 72, 74, 69, 60]  # the six readings as six notes; the film's theme
def section(t0, t1, bpm, chords, style, arc, tune=None, oct_=0, hit=True):
    """chords: [(bass, voicing)] one per bar; arc: list of (fraction, level 0..3) for how much is playing"""
    b = 60 / bpm; bars = int(round((t1 - t0) / (4 * b))); b = (t1 - t0) / (4 * bars) if bars else b
    if hit: orch(t0, [chords[0][0] + 12] + list(chords[0][1]) + [chords[0][1][0] + 12], .75)
    for k in range(bars):
        tb = t0 + k * 4 * b; u = k / bars; lv = [l for q, l in arc if u >= q][-1]; r, v = chords[k % len(chords)]; v = tuple(v); nx = chords[(k + 1) % len(chords)][0]; last = k == bars - 1; fill = k % 4 == 3
        M.put(pad(v, round(4 * b + .5, 3)), tb, 1.0, 0, .45)
        if last: M.put(kick(), tb, .5); M.put(dbass(r, round(2 * b, 3)), tb, .7); M.put(vibe(v[0] + 12), tb, .5, .2, .6); continue
        if style == 'jazz':
            sw = .64 * b
            if lv >= 1:
                for q, m in enumerate([r, v[0] - 12 if v[0] - 12 > r else r + 7, r + 7, nx + (1 if (k % 2) else -1)]): M.put(dbass(m, round(b * .95, 3)), tb + q * b, .8)
                for q in (1, 3): M.put(snap(0), tb + q * b, .34, .1, .35)
            if lv >= 2:
                for q in range(4): M.put(brush(q), tb + q * b, .5, -.25); (q % 2) and M.put(brush(q), tb + q * b + sw, .35, -.25)
                for q, h in ((.0, 0), (1 + .64, 1), (3, 2)): M.put(vibe(v[h % len(v)] + (12 if h else 0)), tb + q * b, .34, .25, .5)
            if lv >= 3:
                M.put(kick(1), tb, .55); M.put(kick(1), tb + 2 * b + sw, .4)
        elif style == 'clock':
            for q in range(4): M.put(tk(2100 if q % 2 else 1650), tb + q * b, .3, .15 if q % 2 else -.15, .4)
            if lv >= 1:
                for q in range(8): M.put(synb(r + (12 if q in (3, 6) else 0), round(b * .42, 3)), tb + q * b / 2, .5 if q % 2 == 0 else .34)
            if lv >= 2:
                for q in range(4): M.put(kick(1), tb + q * b, .55 if q % 2 == 0 else .3)
                for q in range(8): M.put(hat(q), tb + q * b / 2, .5 if q % 2 else .3, .3)
            if lv >= 3:
                for q in range(8): M.put(vibe(v[q % len(v)] + 12), tb + q * b / 2, .17, -.3 + q * .08, .4)
        elif style == 'drift':
            if lv >= 1:
                for q, h in enumerate((0, 1, 2, 1)): M.put(rho(v[h % len(v)] + (0 if q < 3 else 12)), tb + q * b, .5, (-.3, .1, .3, 0)[q], .6)
                M.put(dbass(r, round(3 * b, 3)), tb, .55)
            if lv >= 2:
                for q in range(8): M.put(shaker(q), tb + q * b / 2, .4 if q % 2 else .25, .3)
                M.put(kick(1), tb, .45); M.put(kick(1), tb + 2.5 * b, .3)
            if lv >= 3:
                M.put(strs(tuple(x + 12 for x in v[:3]), round(4 * b, 3)), tb, .5, .1, .5)
        elif style == 'groove':
            if lv >= 1:
                for q, (o, g) in enumerate(((0, 1), (0, .5), (12, .7), (7, .6), (0, .9), (0, .5), (12, .7), (10, .6))): M.put(synb(r + o, round(b * .44, 3)), tb + q * b / 2, .46 * g)
                for q in range(4): M.put(rho(v[q % len(v)]), tb + (q + .5) * b, .34, -.25, .4)
            if lv >= 2:
                for q in range(4): M.put(kick(), tb + q * b, .62 if q % 2 == 0 else .0); q % 2 and M.put(snap(0), tb + q * b, .42, 0, .3)
                for q in range(8): M.put(hat(q), tb + q * b / 2, .55 if q % 2 else .3, .25)
            if lv >= 3:
                M.put(strs(tuple(x + 12 for x in v), round(4 * b, 3)), tb, .5, -.1, .5); M.put(vibe(v[k % len(v)] + 24), tb + 1.5 * b, .22, .3, .6)
        if fill and lv >= 2: [M.put(brush(9), tb + (3 + q / 3) * b, .3 + q * .1) for q in range(3)]
    if tune:
        for u, notes, g in tune: k = round(u * bars); ther([(m + oct_, n * b) for m, n in notes], t0 + k * 4 * b, g)
Dm, Bb, Gm, A7, F, C_, Am, Em = (38, (57, 62, 65)), (34, (58, 62, 65)), (31, (58, 62, 67)), (33, (57, 61, 67)), (41, (57, 60, 65)), (36, (55, 60, 64)), (33, (57, 60, 64)), (40, (55, 59, 64))
Dm9, Ebm = (38, (60, 64, 65)), (39, (58, 63, 67))
six = [(m, 1) for m in MOT]; line = [(74, 3), (69, 1), (72, 2), (65, 2), (62, 4)]; rise_ = [(62, 2), (65, 2), (69, 2), (74, 4)]; sigh = [(77, 2), (74, 2), (69, 4)]
section(0.1, SH['rewind'], 120, [Dm, Dm, Bb, A7], 'clock', [(0, 1), (.3, 2), (.62, 3)], [(.55, [(74, 4), (72, 4), (69, 4)], .7)])
section(SH['ohio'], SH['static'], 96, [Dm9, Bb, F, C_], 'drift', [(0, 1)], [(.35, sigh, .7)], hit=False)
section(SH['static'], SH['nothing'], 120, [Dm, Dm, Bb, A7], 'clock', [(0, 0), (.25, 1), (.45, 2), (.7, 3)], hit=False)
section(SH['what'], SH['cover'], 96, [Gm, A7], 'drift', [(0, 1)], hit=False)
section(SH['cover'] + .35, SH['ch1'], 120, [Dm], 'groove', [(0, 3)], hit=False)
section(SH['ch1'] + .1, SH['ch2'], 104, [Dm9, F, Gm, C_, Bb, F, Gm, A7], 'groove', [(0, 1), (.1, 2), (.3, 1), (.38, 2), (.56, 0), (.66, 1), (.75, 2), (.88, 3)], [(.14, line, .7), (.45, rise_, .6), (.8, sigh, .7)])
section(SH['ch2'] + .1, SH['recorder'], 84, [Dm9, Bb, Gm, A7], 'drift', [(0, 1), (.3, 0), (.42, 1), (.7, 2)], [(.05, six, .6), (.6, sigh, .6)])
section(SH['recorder'], SH['gone'], 112, [Dm, Dm, Bb, Gm, A7, A7], 'clock', [(0, 0), (.2, 1), (.45, 2), (.7, 3)], [(.68, [(62, 4), (65, 4), (72, 4), (74, 6)], .9)], hit=False)
section(SH['launch'], SH['ch3'], 96, [F, C_, Bb, C_], 'drift', [(0, 2), (.5, 3)], hit=False)
section(SH['ch3'] + .1, SH['ch4'], 116, [Gm, Gm, (36, (58, 63, 67)), (38, (57, 60, 66))], 'jazz', [(0, 2), (.12, 1), (.2, 2), (.33, 1), (.42, 3), (.6, 2), (.75, 3), (.9, 1)], [(.13, [(67, 2), (70, 1), (74, 3), (72, 2)], .6), (.8, [(67, 2), (74, 2), (79, 4)], .7)])
section(SH['ch4'] + .1, SH['problem'], 120, [Dm, Dm, F, C_, Bb, Bb, Gm, A7], 'clock', [(0, 2), (.12, 1), (.4, 2), (.75, 3)], [(.5, six, .8)])
section(SH['problem'] + .8, SH['ch5'], 100, [Dm, Ebm, Gm, A7], 'clock', [(0, 0), (.15, 1), (.55, 2), (.85, 1)], hit=False)
section(SH['ch5'] + .1, SH['void'], 92, [Bb, F, Gm, Dm9], 'drift', [(0, 1), (.35, 2), (.8, 1)], [(.3, sigh, .6)])
section(SH['golf'], SH['hole'], 132, [F, (38, (57, 60, 65)), (43, (58, 62, 65)), C_], 'jazz', [(0, 3)], hit=False)
section(SH['hole'], SH['ch6'], 80, [Dm9, Bb, Gm, A7], 'drift', [(0, 0), (.3, 1), (.75, 3)], [(.1, sigh, .7), (.8, rise_, .7)], hit=False)
section(SH['ch6'] + .1, SH['pulsar'], 108, [Dm, Gm, Dm, A7], 'jazz', [(0, 2), (.1, 1), (.35, 2), (.6, 3)], [(.12, [(62, 1), (65, 1), (68, 2), (65, 2), (62, 2)], .6)])
section(SH['pulsar'], SH['weigh'], 120, [Dm, Dm, Bb, F, Gm, A7, F], 'clock', [(0, 1), (.4, 2), (.75, 3)], hit=False)
section(SH['weigh'], SH['refused'], 100, [Gm, Ebm, Dm, A7], 'clock', [(0, 1), (.4, 2)], hit=False)
section(SH['refused'], SH['s2'], 92, [Bb, F, Gm, A7], 'drift', [(0, 1), (.5, 2)], hit=False)
section(SH['s2'] + .1, SH['s3'], 112, [Dm, Gm, Bb, A7], 'jazz', [(0, 2), (.25, 1), (.38, 3), (.75, 1)], [(.42, [(74, 1), (77, 1), (74, 1), (70, 1), (69, 3)], .5)], hit=False)
section(SH['s3'] + .1, SH['s4'], 116, [Gm, Dm, Gm, A7], 'groove', [(0, 1), (.2, 3), (.7, 2)], hit=False)
section(SH['s4'], SH['unproven'], 78, [Dm9, Bb, Ebm, A7], 'drift', [(0, 0), (.2, 1), (.55, 3)], [(.2, six, .8)], hit=False)
section(SH['unproven'], SH['ch7'], 104, [Dm, Gm, A7], 'jazz', [(0, 2), (.6, 1)], hit=False)
section(SH['ch7'] + .1, SH['result'], 108, [F, C_, Dm9, Bb], 'groove', [(0, 2), (.08, 1), (.2, 3), (.45, 1), (.6, 2), (.85, 3)], [(.1, rise_, .7), (.5, line, .6)])
section(SH['onestar'], SH['archive'], 80, [Bb, F, Gm, C_], 'drift', [(0, 1), (.5, 2)], [(.4, sigh, .6)], hit=False)
section(SH['archive'], SH['ch8'], 112, [Dm, Dm, Bb, F, Gm, A7], 'clock', [(0, 1), (.35, 2), (.42, 3), (.75, 1)], [(.35, six, .8)], hit=False)
section(SH['ch8'] + .1, SH['m1'], 104, [Dm, Bb, F, C_, Gm, A7], 'clock', [(0, 1), (.25, 2), (.6, 3)], [(.75, [(62, 2), (65, 2), (69, 2), (73, 3)], .8)])
section(SH['m1'], SH['headline'], 84, [Bb, Gm, A7], 'drift', [(0, 1), (.4, 2)], hit=False)
section(SH['something'] + .5, SH['six8'], 88, [Dm9, Bb, F, C_, Gm, A7], 'drift', [(0, 2), (.4, 3)], [(.35, line, .8)], hit=False)
for t, d in ((SH['ch1'], 1.6), (SH['ch3'], 1.4), (SH['ch4'], 1.4), (SH['ch6'], 1.4), (SH['ch7'], 1.4), (SH['ch8'], 1.4), (SH['gone'], 2.0), (SH['bigger'] + 3, 1.6), (SH['six8'], 1.6)): M.put(riser(d), t - d, .7, 0, .4)
e0 = SH['last'] + 1.55  # the end: the six notes come home on a D major chord
for i, m in enumerate(MOT): M.put(vibe(m + 12), e0 + i * .26, .5, -.3 + i * .12, .9)
for q, v in ((0, (38, 50, 57, 62, 66)), ): M.put(pad(v, 6.0), e0, 1.6, 0, .6); M.put(strs((62, 66, 69, 74), 5.6), e0 + 1.4, 1.0, 0, .7); orch(e0, (50, 57, 62, 66, 69, 74), .9)
ther([(74, 1.2), (78, 1.2), (81, 2.2)], e0 + 1.6, .9)
# ------------------------------------------------------------------ effects
bank = {}
def L(n):
    if n not in bank: x, r = sf.read(BANK + n + '.wav', always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]; bank[n] = (x / (np.abs(x).max() + 1e-9)).astype(F32)
    return bank[n]
def cut(x, d, a=.01, r=.12):
    n = int(d * SR)
    if len(x) < n: x = np.concatenate([x] * (n // len(x) + 1))
    x = x[:n].copy(); t = np.arange(n) / SR; return x * env(t, d, a, min(r, d / 2))[:, None]
def pit(x, r): i = np.arange(int(len(x) / r)) * r; return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def gl(a, b, d, k=1.): t = T(d); u = (t / d) ** k; return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** u) / SR) * env(t, d, .01, .06)
def ping(h, d=1.2): t = T(d); return np.sin(2 * np.pi * h * t) * np.exp(-t / (d / 4)) * np.minimum(1, t / .004)
def bellx(h, d=1.6): t = T(d); return sum(a * np.sin(2 * np.pi * h * r * t) * np.exp(-t / (d / 4 / r ** .5)) for r, a in ((1, 1), (2.76, .5), (5.4, .25), (8.9, .1))) * .5
def swp(d, a, b, w=.5): t = T(d); u = t / d; n = noise(d); return (bp(n, a, a * 2.2) * (1 - u) + bp(n, b, b * 2.2) * u) * np.sin(np.pi * u ** w) ** 1.5
PEN = [62, 64, 65, 67, 69, 71, 72, 74, 76]; cnt = {}; END = {}
for e in sorted(I['ev'], key=lambda e: e['t']):
    t, s, g, d, n = e['t'], e['s'], e.get('gain', 1), e.get('d') or 0, e.get('n') or 0; v = cnt.get(s, 0); cnt[s] = v + 1; p = lambda x, G=1., pan=0., wet=0., o=0.: X.put(x, t + o, G * g, pan, wet); pn = ((v * .618) % 1 - .5) * .5; fl = f'flap{v % 5 + 1}'
    if s == 'slam': p(L('impact2')[:SR * 3], .55, 0, .2); p(L('stamp'), .5)
    elif s == 'boom': p(pit(L('boomw'), 1.1 + v % 3 * .06)[:SR * 3], .5, 0, .15)
    elif s == 'finale': p(L('boomw'), .5, 0, .3)
    elif s in ('slap', 'pin'): p(pit(L('stamp'), 1.25 + v % 4 * .12), .34, pn, .1); p(L(fl)[:int(.3 * SR)], .16, pn)
    elif s == 'slapx4': [p(pit(L('stamp'), 1.35 + (v + i) % 4 * .13), .24, (i - 2.5) * .12, .1, i * .055) for i in range(6)]
    elif s == 'stamp': p(L('stamp'), .75, 0, .2); p(L('impact')[:int(.9 * SR)] * np.exp(-T(.9) / .15)[:, None], .4)
    elif s == 'stop': p(L('door'), .5, 0, .25)
    elif s == 'thud': p(pit(L('impact'), 1.3)[:SR], .4, 0, .15)
    elif s == 'crash': p(L('impact')[:SR * 3], .6, 0, .2); [p(pit(L('crumple'), .8 + i * .15), .4, -.4 + i * .27, .1, i * .09) for i in range(4)]
    elif s in ('pen', 'scratch'): c = cut(L('pencil'), d or .4, .01, .05); p(hp(c, 300) * 1.3, .5 if s == 'pen' else .28, .15); p(lp(c, 1400), .5)
    elif s in ('page', 'tear'):
        if s == 'page': p(L('flap%d' % (1, 3, 5)[v % 3]), .3, pn, .08)
        else: x = T(.42); q = noise(.42) * (rng.random(len(x)) > .6); p(hp(q, 900) * env(x, .42, .02, .1) * (.5 + .5 * saw(x * 38) ** 2) * .3, .8, 0, .1); p(L('crumple'), .35)
    elif s == 'pages': [p(L(f'flap{i % 5 + 1}')[:int(.35 * SR)], .26, (i % 3 - 1) * .3, 0, i * .14) for i in range(int((d or 1) / .14))]
    elif s == 'flip': p(pit(L(fl), 1.25 + v % 3 * .1)[:int(.32 * SR)], .26, pn)
    elif s in ('whoosh', 'whoosh2'): p(pit(L(s), .9 + v % 4 * .08), .24, pn, .1)
    elif s == 'rewind': x = pit(L('machine'), 3.); p(cut(x, d), .3); p(gl(500, 2600, d) * .05 * (1 + saw(T(d) * 22))); [p(L(f'flap{i % 5 + 1}')[:int(.12 * SR)][::-1], .2, 0, 0, i * .09) for i in range(int(d / .09))]
    elif s in ('crickets', 'birds', 'machine', 'motor'): p(cut(L(s), d or 3, .5, .8), dict(crickets=.12, birds=.14, machine=.35, motor=.1)[s])
    elif s in ('windlow',): p(lp(cut(L('wind'), d or 3, .8, .9), 900), .6)
    elif s == 'creak': p(L('creak2'), .4, -.2, .2)
    elif s == 'strain': p(cut(L('creak'), d, .1, .1), .4, .1, .1)
    elif s in ('static', 'noise'): x = T(d or 1.5); q = bp(noise(d or 1.5), 500, 3800) * (.6 + .4 * np.sin(2 * np.pi * 1.7 * x)) + .3 * np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(2 * np.pi * .7 * x)) / SR); p(q * env(x, d or 1.5, .05, .3) * .07)
    elif s == 'flipclock': [p(L('relay')[:int(.2 * SR)], .3, 0, .1, i * .12) for i in range(3)]
    elif s == 'ticktock': [p(pit(L('clock'), 1 if i % 2 else .84), .3, .3 if i % 2 else -.3, .1, i * .5) for i in range(int((d or 2) / .5))]
    elif s == 'ticks': [p(L('tick'), .28, 0, .05, i * .16) for i in range(int((d or 1) / .16))]
    elif s in ('tick', 'tinytick'): p(L('tick'), .4 if s == 'tick' else .22, pn, .08)
    elif s == 'tally': [p(pit(L('pencil')[int(.1 * SR):int(.22 * SR)], 1 + i % 3 * .1), .35, 0, 0, i * (d or 2) / 12) for i in range(12)]
    elif s in ('relay', 'click', 'switch', 'lamp', 'lampoff'):
        p(L('relay2' if v % 2 else 'relay'), dict(relay=.32, click=.4, switch=.75, lamp=.45, lampoff=.55)[s], pn if s == 'relay' else 0, .2)
        if s == 'lamp': p(np.sin(2 * np.pi * 120 * T(.6)) * env(T(.6), .6, .03, .4) * .06)
        if s == 'lampoff': p(L('door'), .3, 0, .5)
    elif s == 'dial': [p(L('tick')[:int(.1 * SR)], .3, 0, .05, i * .07) for i in range(int((d or 1) / .07))]
    elif s == 'note': m = MOT[n % 6]; p(vibe(m + 12), .46, (n - 2.5) * .12, .5); p(synb(m - 12, .4), .24)
    elif s == 'note2': p(vibe(PEN[n % 9] + 12), .5, (n - 4) * .08, .4)
    elif s == 'wow': p(gl(300, 1150, .5, .6) * .11, 1, 0, .7); [p(vibe(m), .35, 0, .7, .1) for m in (74, 78, 81)]
    elif s in ('pulse',): p(ping(620 if v % 2 else 520, 1.8) * .2, 1, pn, .9)
    elif s == 'ding': p(bellx(1320 * (1.25 if n else 1), 1.6) * .22, 1, pn, .4)
    elif s == 'bell': [p(bellx(1760, 1.2) * .2, 1, 0, .3, i * .09) for i in range(3)]
    elif s == 'chime': [p(bellx(q, 2.2) * .13, 1, 0, .7, i * .07) for i, q in enumerate((1175, 1480, 1760, 2350))]
    elif s == 'ring': [p(bellx(1500 + 300 * (i % 2), .3) * .14, 1, 0, .3, (i // 14) * 1.0 + (i % 14) * .045) for i in range(28)]
    elif s in ('rise', 'grow', 'climb'): x = d or .5; p(gl(180, 760, x, 1.3) * .07, 1, 0, .4); p(swp(x, 400, 2600, 1.6) * .22, 1)
    elif s in ('fall', 'out', 'fadeout'): x = d or .7; p(gl(700, 110, x, .8) * .09, 1, 0, .4)
    elif s == 'waveIn': p(swp(d or 2, 300, 1800, 1.4) * .22, 1, 0, .3); p(gl(140, 420, d or 2) * .06, 1, 0, .5)
    elif s in ('twinkle', 'glow'): [p(bellx(f(PEN[int(rng.integers(9))] + 24), 1.2) * .06, 1, rng.random() * 1.2 - .6, .9, rng.random() * (d or 1.5)) for _ in range(int((d or 1.5) * 6))]
    elif s == 'pops': [p(gl(420 + i * 90, 900 + i * 120, .07) * .16, 1, (i - 2) * .2, .15, i * .075) for i in range(5)]
    elif s == 'launch': p(lp(cut(L('quake'), max(d, 1.5), .1, .8), 700), .8); x = T(d or 1.5); p(lp(noise(d or 1.5), 900) * env(x, d or 1.5, .2, .8) * .22)
    elif s == 'printer': p(cut(L('printer'), d or 3, .05, .3), .32, .1, .05)
    elif s == 'bike': [p(L('tick')[:int(.05 * SR)], .1, 0, 0, i * .11) for i in range(int(d / .11))]; [p(bellx(2300, .7) * .13, 1, .2, .3, .7 + i * .16) for i in range(2)]
    elif s == 'drumroll': k = int(d / .055); [p(brush(i), .15 + .55 * i / k, 0, .1, i * .055) for i in range(k)]
    elif s == 'scan': x = d or 2; p(gl(300, 1500, x) * .05 * (1 + np.sin(2 * np.pi * 14 * T(x))), 1, 0, .3)
    elif s == 'golf': p(L('step'), .3); p(tk(1900), .6); p(swp(.8, 1400, 700) * .12, 1, .3, 0, .06)
    elif s == 'cup': [p(pit(L('latch'), 1.3 - i * .1), .3 / (i + 1), .4, .1, i * .1) for i in range(3)]
    elif s == 'boing': x = T(.9); p(np.sin(2 * np.pi * np.cumsum(230 + 130 * np.sin(2 * np.pi * 11 * x) * np.exp(-x / .3)) / SR) * np.exp(-x / .25) * .22, 1, 0, .2)
    elif s == 'zap': x = T(.32); p(np.sign(np.sin(2 * np.pi * np.cumsum(1600 * np.exp(-x / .08) + 110 + 300 * rng.random(len(x))) / SR)) * np.exp(-x / .09) * .09, 1, pn, .3)
    elif s == 'plane': p(lp(sum(saw(q * T(d)) for q in (88, 89.4, 176)), 700) * env(T(d), d, .6, .8) * .09, 1, .3)
    elif s == 'beeps': [p(np.sin(2 * np.pi * 1420 * T(.09)) * env(T(.09), .09, .004, .02) * .11, 1, -.3 + (i % 3) * .3, .4, i * .24) for i in range(int(d / .24) or 1)]
    elif s == 'comet': p(swp(d, 700, 2200, .8) * .1, 1, 0, .3); p(cut(L('wind2'), d, .8, 1.), .3)
    elif s == 'door': p(L('latch'), .6, 0, .1); p(L('creak2')[:int(.5 * SR)], .25)
    elif s == 'ovenhum': x = T(d); p((np.sin(2 * np.pi * 100 * x) + .4 * np.sin(2 * np.pi * 200 * x) + .2 * lp(noise(d), 900)) * env(x, d, .15, .02) * .1)
    elif s == 'sniff': [p(bp(noise(.13), 1500, 5000) * np.hanning(int(.13 * SR)) * .13, 1, 0, 0, i * .3 + (i // 3) * .3) for i in range(6)]
    elif s == 'shutter': p(L('shutter'), .6, 0, .15)
    elif s in ('drawer', 'slide'): x = max(d, .4); p(lp(cut(L('grass'), x, .03, .08), 2200), .32); s == 'drawer' and p(L('impact')[:int(.6 * SR)] * np.exp(-T(.6) / .1)[:, None], .35, 0, .1, .38)
    elif s == 'crack': p(L('crumple')[:int(.4 * SR)], .5, 0, .1)
    elif s == 'hush': pass
    else: print('no sound for', s)
# a quiet floor under everything: tape hiss and a little projector flutter
hiss = np.stack([hp(noise(8), 2500), hp(noise(8), 2500)], 1); hiss = np.tile(hiss, (N // len(hiss) + 1, 1))[:N].astype(F32) * .0011
# ------------------------------------------------------------------ narration and the mix
VO = np.zeros(N, F32)
for c in CU['cues']:
    x, r = sf.read(H + '/' + c['wav']); x = x if x.ndim == 1 else x.mean(1)
    if r != SR: from scipy.signal import resample_poly; x = resample_poly(x, SR, r)
    q = int(c['t'] * SR); x = x[:N - q]; VO[q:q + len(x)] += x
VO = hp(VO, 75); VO = VO + .22 * bp(VO, 2500, 6000) + .12 * bp(VO, 110, 260); lev = np.sqrt(np.maximum(0, uniform_filter1d(VO.astype(np.float64) ** 2, int(.12 * SR)))); lev = maximum_filter1d(lev, int(.08 * SR)); th = np.percentile(lev[lev > .01], 55); VO = VO * np.minimum(1, (np.maximum(lev, th) / th) ** -.45); VO = VO / np.sqrt(np.mean(VO[lev > .01] ** 2)) * .125
def ir(sec, c, seed): q = np.random.default_rng(seed).normal(size=(int(sec * SR), 2)) * np.exp(-np.arange(int(sec * SR)) / SR / (sec / 4.2))[:, None]; q = hp(lp(q, c), 220); return (q / np.sqrt((q ** 2).sum(0))).astype(F32)
MU = M.d + oaconvolve(M.w, ir(2.4, 4200, 2), axes=0)[:N].astype(F32) * .5; FX = X.d + oaconvolve(X.w, ir(1.7, 5000, 5), axes=0)[:N].astype(F32) * .6
sp = uniform_filter1d(maximum_filter1d((lev > .012).astype(np.float64), int(.35 * SR)), int(.3 * SR)); duck = 1 - .56 * sp
hush = np.ones(N)
for a, b in HUSH: i, j = int(a * SR), int(b * SR); hush[i:j] = 0
hush = uniform_filter1d(hush, int(.25 * SR))
sos = lambda x: float(np.sqrt(np.mean(x ** 2)))
mu = MU * (duck * hush)[:, None]; fx = FX * (1 - .42 * sp)[:, None] * (.15 + .85 * hush)[:, None]
sv = sos(VO[lev > .01]); mu *= .215 * sv / .125 / max(1e-9, sos(mu[sp > .9])) * .125; fx *= 1.0
print('speech rms %.3f  music under speech %.3f  effects %.3f' % (sv, sos(mu[sp > .9]), sos(fx)))
Y = VO[:, None] + mu + fx * .8 + hiss * hush[:, None]
def lim(m, th): q = np.minimum(1, th / np.maximum(maximum_filter1d(np.abs(m).max(1).astype(np.float64), 481), 1e-9)); q = uniform_filter1d(q, 481); return m * q[:, None], 20 * np.log10(q.min())
Y, c1 = lim(Y, .62); Y[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None] ** 1.5; sf.write(OUT, Y, SR, subtype='PCM_24'); print('deepest limiting %.1f dB, peak %.2f, %.2f s' % (c1, np.abs(Y).max(), len(Y) / SR))
if os.environ.get('STEMS'): sf.write(OUT.replace('.wav', '_mu.wav'), mu, SR); sf.write(OUT.replace('.wav', '_fx.wav'), fx, SR); np.save(OUT.replace('.wav', '_sp.npy'), sp[::4800])
