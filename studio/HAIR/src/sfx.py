"""Sound effects made in code, light licensed music, and the final mix.  sfx.py <frames dir> <voice.wav> <out.wav>"""
import sys, os, json, glob, subprocess, numpy as np, soundfile as sf; from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; FR, VO, OUT = sys.argv[1:4]; A = os.path.dirname(os.path.abspath(__file__)) + '/../audio/'; R = np.random.default_rng(2)
def t_(d): return np.arange(int(d * SR)) / SR
def noise(d): return R.normal(0, 1, int(d * SR))
def band(x, lo, hi): return sosfilt(butter(2, (lo, hi), 'bandpass', fs=SR, output='sos'), x)
def env(x, a=.005, r=.08): n = len(x); e = np.ones(n); i = int(a * SR); j = min(n, int(r * SR)); e[:i] = np.linspace(0, 1, i); e[n - j:] *= np.linspace(1, 0, j) ** 2; return x * e
def norm(x): return x / (np.abs(x).max() + 1e-9)
def whoosh(d=.42, up=True):
    n = noise(d); k = t_(d) / d; out = np.zeros(len(n)); N = 12
    for i in range(N):
        a, b = i * len(n) // N, (i + 1) * len(n) // N; f = 300 + 3200 * ((i / N) if up else 1 - i / N); out[a:b] = band(n, f, f * 1.8)[a:b]
    return norm(out * np.sin(np.pi * k) ** 2)
def pop(): x = t_(.11); return norm(env(np.sin(2 * np.pi * (380 + 2600 * x) * x), .003, .09))
def click(): return norm(env(band(noise(.05), 1500, 7000), .001, .045))
def thud(): x = t_(.28); return norm(env(np.sin(2 * np.pi * (110 - 160 * x) * x) + .25 * band(noise(.28), 80, 500), .002, .26))
def snip():
    a = env(band(noise(.06), 3000, 12000), .001, .05); b = env(band(noise(.09), 2500, 9000) + .4 * np.sin(2 * np.pi * 4200 * t_(.09)), .001, .085); return norm(np.concatenate([a * .7, np.zeros(int(.05 * SR)), b]))
def tick(): return norm(env(np.sin(2 * np.pi * 2100 * t_(.035)), .001, .03))
def bubble(): x = t_(.09); return norm(env(np.sin(2 * np.pi * (500 + 3500 * x) * x), .004, .06))
def ding():
    x = t_(.9); return norm(env(sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, a, d in ((1318, 1, 4), (1976, .5, 6), (2637, .25, 9))), .002, .3))
def swish(d=.7): return norm(band(noise(d), 1200, 5000) * np.sin(np.pi * t_(d) / d) ** 3)
def snap(): return norm(env(band(noise(.08), 900, 8000), .0005, .075))
def buzz(): x = t_(.35); return norm(env(np.sign(np.sin(2 * np.pi * 150 * x)) * .6 + np.sin(2 * np.pi * 75 * x), .005, .12))
shots = [json.load(open(f)) for f in sorted(glob.glob(FR + '/S*.json'))]; shots.sort(key=lambda s: s['t0']); END = shots[-1]['t1']
mix = np.zeros(int((END + .5) * SR))
def put(x, t, g):
    i = int(max(0, t) * SR); n = min(len(x), len(mix) - i)
    if n > 0: mix[i:i + n] += x[:n] * g
for k, s in enumerate(shots):
    t0, d, nm = s['t0'], s['t1'] - s['t0'], s.get('name', '')
    if k: put(whoosh(.42, k % 2 == 0), t0 - .2, .16)
    for c in s['cards']: put(pop(), t0 + c[0] * d + .02, .2)
    at = lambda u: t0 + u * d
    if nm == 's_hook': put(whoosh(.6), at(0), .3); [put(snip(), at(u), .3) for u in (.62, .82)]
    if nm == 's_nope': put(buzz(), at(.08), .16); put(swish(), at(.12), .2)
    if nm == 's_stop': [(put(click(), at(u), .4), put(thud(), at(u) + .02, .35)) for u in (.16, .5, .84)]
    if nm == 's_meet': put(ding(), at(.1), .14)
    if nm == 's_cells': [put(bubble(), t, .13) for t in np.arange(at(.05), at(.95), .26)]
    if nm == 's_growing': put(swish(1.1), at(.1), .2); put(ding(), at(.55), .1)
    if nm == 's_dead': put(buzz(), at(.15), .12)
    if nm == 's_shut': put(click(), at(.27), .45); put(thud(), at(.42), .5); put(whoosh(.8, False), at(.4), .2)
    if nm == 's_grow': [put(tick(), t, .2) for t in np.arange(at(0), at(.98), .3)]
    if nm == 's_rest': put(whoosh(.9, False), at(.02), .12); put(swish(), at(.72), .25)
    if nm == 's_hundred': [put(swish(.5), at(u), .14) for u in (.05, .3, .55, .8)]
    if nm == 's_genes': put(swish(1.0), at(.35), .2); put(ding(), at(.85), .12)
    if nm == 's_trim': [put(snip(), at(u), .22) for u in (.2, .38, .7)]
    if nm == 's_snip': put(whoosh(.4), at(.02), .25); put(snip(), at(.24), .55); put(swish(), at(.3), .25); put(thud(), at(.62), .2)
    if nm == 's_tips': [put(swish(.3), at(u), .2) for u in (.27, .42, .57)]; put(snap(), at(.73), .5)
    if nm == 's_record': put(whoosh(1.2), at(.05), .2); put(ding(), at(.46), .2)
    if nm == 's_send': put(bubble(), at(.5), .3); put(ding(), at(.58), .1)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, 'f4').astype(float)
def rms(x): y = x[np.abs(x) > 10 ** (-45 / 20)]; return np.sqrt((y ** 2).mean())
v = load(VO); v = v[:len(mix)]; v *= .12 / rms(v); voice = np.zeros_like(mix); voice[:len(v)] = v
# music: playful for the opening, curious afterwards, ~19 dB under the voice, a little louder in the gaps
mus = np.zeros_like(mix); cut = next((s['t0'] for s in shots if s.get('name') == 's_meet'), 6.0)
for f, a, b in (('Sneaky_Snitch.mp3', 0, cut + .5), ('Investigations.mp3', cut, END + .5)):
    m = load(A + f); m = np.tile(m, int(np.ceil((b - a) * SR / len(m))))[:int(b * SR) - int(a * SR)]; m *= .12 / rms(m); i = int(a * SR); n = min(len(m), len(mus) - i); mus[i:i + n] += env(m, .5, 1.0)[:n]
level = np.convolve(np.abs(voice), np.ones(SR // 5) / (SR // 5), 'same'); duck = 1 - .5 * np.clip(level / .04, 0, 1)
out = voice + mus * .16 * duck + mix * .55; out = np.tanh(out * 1.6) / 1.6
sf.write(OUT, out, SR); print(round(len(out) / SR, 1), 'peak', round(float(np.abs(out).max()), 2))
