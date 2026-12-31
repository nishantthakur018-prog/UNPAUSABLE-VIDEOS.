"""Music + sound effects under the narration.  mix.py <narration.wav> <times.json> <out.wav>
Music: four Scott Buckley tracks (CC BY 4.0, see APPROVAL.md). All effects are made here with numpy."""
import sys, os, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.signal import butter, sosfiltfilt, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
NARR, TIMES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['film', TIMES]; sys.path.insert(0, HERE)
import film                                    # the picture timeline, so sounds land on what is seen
S, TL, END = film.S, film.TL, film.END
J = film.J
SR = 48000; N = int(SR * END); R = np.random.default_rng(7); t = np.arange(N) / SR
st = lambda i: J[i]['start']
bp = lambda x, a, b: sosfiltfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
lp = lambda x, a: sosfiltfilt(butter(2, a, 'low', fs=SR, output='sos'), x)
nz = lambda d: R.standard_normal(int(d * SR))
norm = lambda x: x / (np.abs(x).max() + 1e-9)
tt = lambda d: np.arange(int(d * SR)) / SR
env = lambda pts: np.interp(t, [a for a, _ in pts], [b for _, b in pts])
M = pl.Meter(SR)


def track(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + '/audio/' + name, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, 'f4').reshape(-1, 2).astype(float)
    return x * 10 ** ((-20 - M.integrated_loudness(x)) / 20)


music = np.zeros((N, 2))


def cue(name, a, b, pts, offset=0.0):
    """play track `name` from video time a to b; pts = [(video time, gain)]"""
    x = track(name)[int(offset * SR):]; i, j = int(max(a, 0) * SR), min(N, int(b * SR))
    while len(x) < j - i:                      # loop with a 6 s crossfade
        k = 6 * SR; f = np.linspace(0, 1, k)[:, None]
        x = np.concatenate([x[:-k], x[-k:] * (1 - f) + x[:k] * f, x[k:]])
    g = np.interp(t[i:j], [p for p, _ in pts], [v for _, v in pts])
    edge = np.clip((t[i:j] - a) / 1.5, 0, 1) * np.clip((b - t[i:j]) / 2.0, 0, 1)
    music[i:j] += x[:j - i] * (g * edge)[:, None]


cue('descent.mp3', 0, st(9), [(0, .55), (st(1), .8), (st(4), 1.0), (st(8), .9), (st(9) - 3, .5), (st(9), 0)], 15)
cue('sb_intervention_nomelody.mp3', st(11) - 1, st(19) + 1, [(st(11), .9), (st(17), 1.0), (st(18), .7), (st(19) + 1, 0)])
cue('sb_nightfall.mp3', st(19) - 1, st(36) - .2, [(st(19), .7), (st(23), .8), (st(30), .8), (st(32), .6), (st(36) - 1.5, .5), (st(36) - .2, 0)])
cue('sb_nightfall.mp3', st(37), st(54), [(st(37), .5), (st(42), .8), (st(45), 1.35), (st(46) + 6, 1.45), (st(47), .5), (st(48), .2), (st(49), .4), (st(53), .35)], 95)
cue('sb_fading.mp3', st(54) - .5, st(56), [(st(54), .8), (st(56), .5)])
cue('sb_intervention_nomelody.mp3', st(56), st(60), [(st(56), .6), (st(60), .7)], 40)
cue('sb_intervention_nomelody.mp3', st(60) - .5, st(66), [(st(60), .8), (st(62), 1.15), (st(66), .7)], 100)
cue('sb_fading.mp3', st(66) - 1, END - 3, [(st(66), .7), (st(69), .9), (st(71), .8), (END - 3, 0)], 30)

fx = np.zeros((N, 2))


def put(at, x, g=1.0, pan=0.0):
    i = int(max(at, 0) * SR); x = x[:max(0, N - i)]
    fx[i:i + len(x)] += np.stack([x * np.sqrt(.5 - pan / 2), x * np.sqrt(.5 + pan / 2)], 1) * g * 1.41


def fade(x, a=.5, b=.8):
    q = np.arange(len(x)) / SR; d = len(x) / SR
    return x * np.clip(q / a, 0, 1) * np.clip((d - q) / b, 0, 1)


def wind(d): x = bp(nz(d), 150, 700); return fade(norm(x * (1 + .5 * np.sin(2 * np.pi * .17 * tt(d)))), 1.5, 1.5)
def rumble(d): return fade(norm(lp(nz(d), 90)), 1.0, 1.0)
def water(d): x = bp(nz(d), 300, 1400); return fade(norm(x * (1 + .8 * np.sin(2 * np.pi * .4 * tt(d)) * np.sin(2 * np.pi * .13 * tt(d)))), 1, 1)
def blip(f): q = tt(.09); return np.sin(2 * np.pi * np.cumsum(f * (1 + 4 * q)) / SR) * np.sin(np.pi * q / .09) ** 2
def bubbles(at, d, rate, g=.05):
    for a in np.sort(R.uniform(0, d, int(d * rate))): put(at + a, blip(R.uniform(250, 900)), g * R.uniform(.4, 1), R.uniform(-.7, .7))
def whoosh(d=.7): q = tt(d); return norm(bp(nz(d), 300, 2200) * np.sin(np.pi * q / d) ** 3)
def thud(): q = tt(.6); return norm(np.sin(2 * np.pi * (70 * q - 25 * q * q)) * np.exp(-q * 8) + .5 * lp(nz(.6), 300) * np.exp(-q * 20))
def slap(): q = tt(.16); return norm(bp(nz(.16), 900, 4000) * np.exp(-q * 35))
def tick(): q = tt(.06); return np.sin(2 * np.pi * 1900 * q) * np.exp(-q * 90)
def ping(f=880): q = tt(1.4); return norm(np.sin(2 * np.pi * f * q) * np.exp(-q * 3) + .3 * np.sin(2 * np.pi * 2.01 * f * q) * np.exp(-q * 5)) * np.clip(q / .005, 0, 1)
def boil(d): x = lp(nz(d), 500) * (1 + .6 * lp(nz(d), 12) * 8); u = tt(d) / d; return fade(norm(x) * u ** 1.5, .2, .4)


nxt = lambda k: TL[k + 1][0] if k + 1 < len(TL) else END
for k, (s, tr, fn, kw) in enumerate(TL):
    d = nxt(k) - s
    if k and tr != 'cut': put(s - .1, whoosh(.6), .07)
    if fn is S.bulge: put(s, wind(d + .5), .07); put(s + d * .3, rumble(min(d * .7, 5)), .16)
    elif fn is S.map_:
        put(s, whoosh(1.4), .08)
        for j, _ in enumerate(kw.get('pins', ('x',))): put(s + .95 + .9 * j, thud(), .14)
    elif fn is S.valley:
        put(s, wind(d + .5), .045 if kw.get('sky') != 'dawn' else .02)
        if kw.get('sound'): put(s + .5, rumble(d - .5), .25); bubbles(s + d * .5, d * .5, 6, .04)
        if kw.get('cloud', 0) > .3: put(s, fade(norm(bp(nz(d), 200, 1200)), 2, 1), .05)
    elif fn is S.lamp:
        oa = kw.get('out_at', .55)
        if oa > 0: put(s + d * oa, whoosh(.9), .08)
    elif fn is S.suspects:
        put(s, slap(), .15)
        if kw.get('stamp_at') is not None: put(s + kw['stamp_at'] + .1, thud(), .3); put(s + kw['stamp_at'] + .1, slap(), .12)
    elif fn is S.crater:
        put(s, water(d + .5), .035)
        if kw.get('wave'): put(s + 1.0, fade(norm(bp(nz(2.6), 200, 3000)), 1.6, .9), .2)
        if kw.get('sample'): bubbles(s + .5, d - .5, 14, .06)
    elif fn is S.co2: put(s + .3, ping(520), .06); put(s + 1.6, ping(660), .05); bubbles(s + 1.6, max(.5, d - 1.6), 5, .035)
    elif fn is S.section:
        put(s, water(d + .5), .03)
        if kw.get('magma'): put(s, rumble(d + .5), .2); bubbles(s, d, 2, .05)
        if kw.get('springs'): bubbles(s, d, 5, .03)
        if kw.get('leak') or kw.get('mixing'): bubbles(s, d, 8, .035)
        if kw.get('blob'): put(s + kw['blob'], fade(boil(max(2, d - kw['blob'])), .3, .4), .12); bubbles(s + kw['blob'], max(1, d - kw['blob']), 12, .045)
        if kw.get('runaway'): put(s, boil(d), .25); bubbles(s, d, 30, .045)
        if kw.get('pipe', 0) >= 2: put(s, water(d + .3), .07); bubbles(s, d, 16, .035)
        if kw.get('pipe') == 1: put(s + .2, thud(), .12)
        if kw.get('gauge'):
            for a in np.arange(.6, d * .7, .7): put(s + a, tick(), .09)
    elif fn is S.bottle:
        oa = kw.get('opened')
        if oa is not None: put(s + oa, slap(), .2); put(s + oa, fade(norm(bp(nz(min(3, d)), 2500, 9000)), .03, 2), .16); bubbles(s + oa, d - oa, 18, .04)
    elif fn is S.graph:
        for a in np.arange(1.0, min(d, 1 + d * .65), .5): put(s + a, tick(), .07)
    elif fn is S.triggers:
        f = kw.get('focus', 0)
        if f == 0: put(s + 1.4, rumble(1.6), .3); put(s + 2.2, thud(), .2)
        if f == 1: put(s, fade(norm(bp(nz(d), 1500, 7000)), .8, .8), .05)
        if f == 2: bubbles(s + .5, d - .5, 8, .045)
    elif fn is S.plate:
        if kw.get('n') == 3: put(s, boil(d), .2); bubbles(s, d, 20, .04)
        elif kw.get('n') == 5: put(s, water(d + .3), .13); bubbles(s, d, 8, .03)
        else: put(s, fade(norm(bp(nz(d), 180, 900)), 1.5, 1), .05)
    elif fn is S.cloudmap: put(s, fade(norm(bp(nz(d), 180, 900)), 1.5, 1.5), .06)
    elif fn is S.meter:
        for j in range(3): put(s + .4 + j * (d - 2) / 3, ping(300 - 40 * j), .06)
    elif fn is S.weights: put(s + 1.0, thud(), .25)
    elif fn is S.question and st(36) - 1 > s or (fn is S.question and s > st(37)): put(s + .2, ping(440), .05)
    elif fn is S.depth: put(s, water(d + .3), .03)
    elif fn is S.endcard: put(s, water(d), .05); put(END - 2.2, blip(300), .12)

# the one big hit: the eruption
q = tt(3.0); put(st(46), norm(np.sin(2 * np.pi * (48 * q - 5 * q * q)) * np.exp(-q * 1.6) + lp(nz(3.0), 1200) * np.exp(-q * 5)), .5)

v, r = sf.read(NARR); v = resample_poly(v, SR, r); vo = np.zeros(N); vo[:len(v)] = v[:N]
vo = sosfiltfilt(butter(2, 70, 'high', fs=SR, output='sos'), vo)
e = np.sqrt(lp(vo ** 2, 12).clip(1e-9)); vo *= (np.maximum(e, .03) / .03) ** -.25
vo = np.stack([vo, vo], 1)
lev = lambda x, l: x * 10 ** ((l - M.integrated_loudness(x)) / 20)
vo = lev(vo, -15.0); music = lev(music, -27.0); fx *= .55
key = np.sqrt(lp(vo[:, 0] ** 2, 3).clip(0)); duck = 1 - .45 * np.clip(key / .05, 0, 1)
music *= duck[:, None]; fx *= (.5 + .5 * duck)[:, None]
mix = lev(vo + music + fx, -14.2); pk = 10 ** (-1.6 / 20)
G = uniform_filter1d(minimum_filter1d(np.minimum(1, pk / np.maximum(np.abs(mix).max(1), 1e-6)), int(.012 * SR)), int(.01 * SR))
mix = np.clip(mix * G[:, None], -pk, pk)
sf.write(OUT, mix, SR, subtype='PCM_16')
print('loudness %.1f LUFS, true peak %.2f dB, %.1f s' % (M.integrated_loudness(mix), 20 * np.log10(np.abs(resample_poly(mix, 4, 1)).max()), END))
