"""Original music bed + sound effects for the sunburn short, synthesized with numpy (no samples).
Writes audio/music.wav, audio/sfx.wav and audio/mix.wav (voice + ducked music + sfx).  Run from the project folder."""
import numpy as np, soundfile as sf

SR = 44100
DUR = 34.6
N = int(SR * DUR)
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    tt = np.arange(n) / SR; return e * np.exp(-tt / max(r, 1e-4))
def add(buf, x, s, g=1.0):
    i = int(s * SR)
    if i < 0: x = x[-i:]; i = 0
    k = min(len(x), len(buf) - i)
    if k > 0: buf[i:i + k] += x[:k] * g
def lp(x, fc):  # one-pole low-pass
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
def fft_bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, shape='exp'):
    tt = t_(d); u = tt / d
    f = f0 * (f1 / f0) ** u if shape == 'exp' else f0 + (f1 - f0) * u
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

# ===================== MUSIC =====================
BPM = 112; beat = 60 / BPM; bar = beat * 4
mus = np.zeros(N)
def pluck(f, d=0.35, bright=1.0):
    tt = t_(d)
    x = np.sin(2 * np.pi * f * tt) + 0.35 * bright * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * bright * np.sin(2 * np.pi * 3 * f * tt)
    return x * env(len(tt), 0.003, d * 0.28)
def pad(freqs, d, a=0.4):
    tt = t_(d); x = np.zeros(len(tt))
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):
            x += np.sin(2 * np.pi * f * (1 + det / 100) * tt + rng.uniform(0, 6))
    e = np.minimum(1, tt / a) * np.minimum(1, (d - tt) / a)
    return x / (len(freqs) * 3) * e
def kick():
    tt = t_(0.35); return np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-tt * 30)) / SR) * env(len(tt), 0.001, 0.12)
def hat(): return fft_bp(noise(0.06), 7000, 15000) * env(int(0.06 * SR), 0.001, 0.015)
def clap(): return fft_bp(noise(0.2), 900, 5000) * env(int(0.2 * SR), 0.002, 0.05)

# sections: (start, end, chords as midi roots, mood)
BRIGHT = [[60, 64, 67, 71], [57, 60, 64, 67], [65, 69, 72, 76], [67, 71, 74, 77]]   # Cmaj7 Am7 Fmaj7 G7
DARK = [[57, 60, 64], [53, 57, 60], [55, 58, 62], [52, 55, 59]]                     # Am F Gm Em
SECTIONS = [(0.0, 7.9, BRIGHT, 'bright'), (8.15, 16.3, BRIGHT, 'curious'), (16.3, 28.8, DARK, 'dark'), (28.8, DUR, BRIGHT, 'resolve')]
for s0, s1, chords, mood in SECTIONS:
    t = s0; bi = 0
    while t < s1 - 0.05:
        ch = chords[bi % len(chords)]
        d = min(bar, s1 - t)
        add(mus, pad([mtof(m - 12) for m in ch], d + 0.3, 0.3), t, 0.22 if mood != 'dark' else 0.3)
        add(mus, pluck(mtof(ch[0] - 24), d * 0.9, 0.3) * 0.0, t)
        # bass
        for k in range(4):
            bt = t + k * beat
            if bt < s1: add(mus, pluck(mtof(ch[0] - 24 + (7 if k == 2 else 0)), beat * 0.9, 0.4), bt, 0.35)
        # arpeggio
        step = beat / 2
        pat = [0, 1, 2, 3, 2, 1, 3, 1] if mood != 'dark' else [0, 2, 1, 2, 0, 2, 1, 2]
        for k in range(8):
            at = t + k * step
            if at >= s1: break
            m = ch[pat[k] % len(ch)] + (12 if mood in ('bright', 'resolve') else 0)
            add(mus, pluck(mtof(m), 0.3, 0.9), at, 0.16 if mood != 'dark' else 0.12)
        # drums
        for k in range(4):
            bt = t + k * beat
            if bt >= s1: break
            if mood != 'dark' or k % 2 == 0: add(mus, kick(), bt, 0.55)
            if k % 2 == 1 and mood in ('bright', 'resolve'): add(mus, clap(), bt, 0.18)
            for hh in (0, 0.5):
                if bt + hh * beat < s1: add(mus, hat(), bt + hh * beat, 0.09 if mood != 'curious' else 0.06)
        t += bar; bi += 1
# final chord ring-out
add(mus, pad([mtof(m) for m in [60, 64, 67, 72]], 2.0, 0.05), 33.3, 0.3)
mus = np.tanh(mus * 1.4) * 0.6

# ===================== SFX =====================
fx = np.zeros(N)
def whoosh(d=0.45, up=True):
    n = int(d * SR); x = noise(d); y = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        u = i / n; fc = 400 + 3500 * (u if up else 1 - u)
        y[i:i + blk] = fft_bp(x[max(0, i - 2048):i + blk], fc * 0.6, fc * 1.6)[-len(x[i:i + blk]):]
    return y * np.sin(np.pi * np.arange(n) / n) ** 2
def zap(f0=300, f1=2400, d=0.5):
    x = sweep(f0, f1, d); x = np.sign(x) * np.abs(x) ** 0.6
    return x * np.minimum(1, t_(d) / 0.02) * np.exp(-t_(d) * 2.5)
def ping(f=1800, d=0.4): return np.sin(2 * np.pi * f * t_(d)) * env(int(d * SR), 0.001, 0.08) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t_(d)) * env(int(d * SR), 0.001, 0.05)
def boom(d=1.2, f=55):
    tt = t_(d); return np.sin(2 * np.pi * np.cumsum(f + 80 * np.exp(-tt * 18)) / SR) * env(len(tt), 0.002, 0.35)
def crunch(d=0.5): return fft_bp(noise(d), 300, 9000) * env(int(d * SR), 0.001, 0.08)
def sizzle(d):
    x = fft_bp(noise(d), 2500, 12000)
    crack = (rng.random(len(x)) < 0.0009) * rng.uniform(0.5, 1.5, len(x))
    c = np.convolve(crack, np.exp(-np.arange(200) / 30), 'same')
    return x * 0.35 * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * t_(d))) + fft_bp(c, 1500, 9000) * 2
def waves(d):
    x = lp(noise(d), 900) * 3
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * t_(d) / 4.2 - 1.2) ** 2
    return x * sw
def gull(d=0.5):
    tt = t_(d); f = 1500 + 700 * np.sin(np.pi * tt / d) - 600 * tt / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2
def fade(x, a=0.3, b=0.5):
    n = len(x); e = np.ones(n); ai, bi = int(a * SR), int(b * SR); e[:ai] = np.linspace(0, 1, ai); e[-bi:] = np.linspace(1, 0, bi); return x * e
def bubble(f):
    d = 0.08; return sweep(f, f * 1.8, d) * env(int(d * SR), 0.002, 0.03)

# beach ambience on the beach shots
for a, b in [(0.0, 7.95), (8.05, 13.7), (25.8, 28.8), (31.8, DUR)]:
    add(fx, fade(waves(b - a), 0.15, 0.25), a, 0.10)
for s in (0.6, 1.4, 9.2, 32.6): add(fx, gull(0.45), s, 0.05)
# skin reddening: rising tone + tingle, pain sting
add(fx, sweep(200, 900, 2.0) * np.linspace(0, 1, int(2.0 * SR)) * 0.25, 2.2, 0.35)
add(fx, fft_bp(noise(1.0), 3000, 9000) * np.linspace(0, 1, int(SR)) ** 2, 2.6, 0.1)
add(fx, zap(900, 300, 0.35), 3.15, 0.35)
# frying pan
add(fx, whoosh(0.4), 4.15, 0.5)
add(fx, fade(sizzle(3.55), 0.1, 0.3), 4.4, 0.55)
add(fx, boom(0.6, 70), 4.4, 0.4)
# "But": tape stop into black, hit
add(fx, sweep(800, 60, 0.35) * env(int(0.35 * SR), 0.001, 0.2), 7.7, 0.5)
add(fx, boom(1.2, 45), 8.02, 0.8)
# thermometer falls
add(fx, sweep(1400, 500, 1.3, 'lin') * np.exp(-t_(1.3) * 1.2), 8.3, 0.12)
for k in range(6): add(fx, ping(1200 - k * 110, 0.12), 8.35 + k * 0.2, 0.08)
# UV rays from the sun
add(fx, whoosh(0.5), 10.35, 0.5)
for i in range(6):
    t0 = 10.6 + 0.35 + i * 0.22
    add(fx, zap(250 + 40 * i, 2600, 0.9), t0, 0.16)
    add(fx, ping(1700 + 120 * i, 0.3), t0 + 0.9, 0.12)
# photons into skin
add(fx, whoosh(0.45), 13.45, 0.5)
for i in range(6):
    t0 = 13.7 + 0.2 + i * 0.25
    add(fx, zap(1800, 500, 0.45), t0, 0.12)
    add(fx, boom(0.35, 90), t0 + 0.5, 0.25)
# DNA smash
add(fx, whoosh(0.4), 16.05, 0.5)
add(fx, zap(300, 3000, 0.95), 16.3, 0.22)
add(fx, boom(1.6, 40), 17.25, 1.0)
add(fx, crunch(0.6), 17.25, 0.6)
for k in range(10): add(fx, ping(rng.uniform(2500, 5000), 0.25), 17.27 + rng.uniform(0, 0.4), 0.06)
# cell alarm, blebbing, burst
add(fx, whoosh(0.4), 18.25, 0.45)
for k in range(7): add(fx, sweep(700, 950, 0.18) * env(int(0.18 * SR), 0.005, 0.1), 18.7 + k * 0.2, 0.14)
for k in range(26): add(fx, bubble(rng.uniform(250, 600)), 20.0 + rng.uniform(0, 1.5), 0.25)
add(fx, boom(1.0, 60), 21.55, 0.8)
add(fx, fft_bp(noise(0.5), 500, 8000) * env(int(0.5 * SR), 0.001, 0.12), 21.55, 0.6)
add(fx, whoosh(0.9, False), 21.6, 0.3)
# blood floods: heartbeat + rushing flow + inflating swell
add(fx, whoosh(0.45), 22.25, 0.5)
for k in range(7):
    bt = 22.6 + k * 0.5
    add(fx, boom(0.25, 50), bt, 0.6); add(fx, boom(0.2, 45), bt + 0.17, 0.35)
add(fx, fade(lp(noise(3.3), 400) * 4, 0.6, 0.4), 22.5, 0.25)
add(fx, sweep(120, 420, 2.0) * np.linspace(0, 1, int(2 * SR)) * 0.4, 23.7, 0.3)
# red, hot, swollen
add(fx, whoosh(0.45), 25.55, 0.5)
add(fx, fade(sizzle(3.0), 0.2, 0.4), 25.8, 0.3)
for k in range(5): add(fx, boom(0.3, 55), 25.9 + k * 0.55, 0.4)
# sunscreen squirt + blocked rays
add(fx, whoosh(0.45), 28.55, 0.5)
sq = fft_bp(noise(0.45), 200, 1800) * np.sin(np.pi * t_(0.45) / 0.45) * (1 + 0.5 * np.sin(2 * np.pi * 18 * t_(0.45)))
add(fx, sq, 28.95, 0.6)
for i in range(7):
    ta = 28.8 + 1.0 + i * 0.16 + 0.55
    add(fx, zap(2000, 600, 0.5), ta - 0.5, 0.08)
    add(fx, ping(2400 + 150 * i, 0.25), ta, 0.15)
    add(fx, fft_bp(noise(0.12), 3000, 10000) * env(int(0.12 * SR), 0.001, 0.03), ta, 0.15)
# protected: ray fizzles + happy sting
add(fx, whoosh(0.45), 31.55, 0.5)
for i in range(5): add(fx, ping(2000 + 200 * i, 0.3), 31.8 + 0.2 + i * 0.3 + 0.8, 0.08)
for k, m in enumerate([72, 76, 79, 84]): add(fx, pluck(mtof(m), 0.6), 33.3 + k * 0.08, 0.25)

# ===================== MIX =====================
import os
vo, sr = sf.read('audio/vo.wav')
if vo.ndim > 1: vo = vo.mean(1)
if sr != SR:
    from scipy.signal import resample_poly
    vo = resample_poly(vo, SR, sr)
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
# duck music under the voice
e = np.abs(v); e = lp(e, 6); e = e / (e.max() + 1e-9)
duck = 1 - 0.55 * np.clip(e * 3, 0, 1)
fx = fx / (np.max(np.abs(fx)) + 1e-9)
m = mus / (np.max(np.abs(mus)) + 1e-9)
out = v * 1.0 + m * 0.20 * duck + fx * 0.42
out = np.tanh(out * 1.1) / np.tanh(1.1)
fadeout = np.ones(N); fo = int(0.5 * SR); fadeout[-fo:] = np.linspace(1, 0, fo)
out *= fadeout
sf.write('audio/music.wav', m * 0.8, SR); sf.write('audio/sfx.wav', fx * 0.8, SR)
sf.write('audio/mix.wav', out, SR)
print('mix ok', len(out) / SR)
