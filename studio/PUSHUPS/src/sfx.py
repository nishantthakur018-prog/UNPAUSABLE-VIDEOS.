"""Sound effects made in code, licensed music in three moods, final mix.  sfx.py <cuts.json> <voice.wav> <out.wav>"""
import sys, os, json, subprocess, numpy as np, soundfile as sf; from scipy.signal import butter, sosfilt
SR = 48000; CJ, VO, OUT = sys.argv[1:4]; D = os.path.dirname(os.path.abspath(__file__)); A = D + '/../audio/'; R = np.random.default_rng(2)
src = open(D + '/../../HAIR/src/sfx.py').read(); exec(src[src.index('def t_('):src.index('shots = [json')])     # same sound makers as the hair video
C = json.load(open(CJ)); CUT = C['cut']; END = C['end']; mix = np.zeros(int((END + .1) * SR))
def put(x, t, g):
    i = int(max(0, t) * SR); n = min(len(x), len(mix) - i)
    if n > 0: mix[i:i + n] += x[:n] * g
def at(n, u): return CUT[n - 1] + u * (CUT[n] - CUT[n - 1])
for k in range(1, 18): put(whoosh(.4, k % 2 == 0), CUT[k] - .18, .14)
for u in (0, .45): put(thud(), at(1, u), .45)
for u in (.05, .25, .45, .65): put(thud(), at(2, u), .35); put(click(), at(2, u), .25)
put(ding(), at(3, .15), .12); [put(tick(), at(4, u), .25) for u in (0, .17, .33, .5, .67, .83)]; put(swish(.8), at(4, .75), .2)
[put(pop(), at(5, u), .3) for u in (.1, .32, .54)]; put(ding(), at(6, .3), .1); put(swish(1.2), at(7, .1), .18); put(whoosh(1.2), at(8, .1), .2); put(ding(), at(8, .75), .14)
[put(bubble(), t, .08) for t in np.arange(at(9, .2), at(9, .9), .35)]; [put(tick(), t, .12) for t in np.arange(at(10, .05), at(10, .9), .28)]
for t in np.arange(at(11, .55), at(11, .98), .75): put(thud(), t, .3); put(thud(), t + .22, .18)
put(swish(), at(12, 0), .2); [put(pop(), at(13, u), .22) for u in (.1, .4, .7)]; [put(click(), t, .2) for t in np.arange(at(14, .02), at(14, .6), .22)]; put(buzz(), at(14, .72), .08)
[put(thud(), at(16, u), .4) for u in (.08, .45, .75)]; put(whoosh(1.4), at(17, .1), .15); put(pop(), at(18, .1), .3); put(whoosh(.7, False), at(18, .7), .2)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, 'f4').astype(float)
def rms(x): y = x[np.abs(x) > 10 ** (-45 / 20)]; return np.sqrt((y ** 2).mean())
v = load(VO)[:len(mix)]; v = v * (.12 / rms(v)); voice = np.zeros_like(mix); voice[:len(v)] = v
mus = np.zeros_like(mix)
for f, a, b in (('Volatile_Reaction.mp3', 0, CUT[4] + .5), ('Inspired.mp3', CUT[4], CUT[14] + .5), ('Wallpaper.mp3', CUT[14], END)):
    m = load(A + f)[int(8 * SR):]; L = int(b * SR) - int(a * SR); m = np.tile(m, int(np.ceil(L / len(m))))[:L]; m = m * (.12 / rms(m)); i = int(a * SR); n = min(L, len(mus) - i); mus[i:i + n] += env(m, .5, 1.0)[:n]
gain = np.ones_like(mus); gain[int(at(11, .5) * SR):int(CUT[11] * SR)] = .15                        # music drops out at the twist
gain = np.convolve(gain, np.ones(SR // 8) / (SR // 8), 'same')
level = np.convolve(np.abs(voice), np.ones(SR // 5) / (SR // 5), 'same'); duck = 1 - .5 * np.clip(level / .04, 0, 1)
out = voice + mus * .17 * duck * gain + mix * .55; out = np.tanh(out * 1.6) / 1.6
sf.write(OUT, out, SR); print(round(len(out) / SR, 1), 'peak', round(float(np.abs(out).max()), 2))
