"""Original music + sound design for "How your phone camera focuses", synthesized with numpy.
Writes audio/music.wav, audio/sfx.wav, audio/mix.wav. Run from the project folder."""
import numpy as np, soundfile as sf
from scipy.signal import lfilter

SR = 44100; DUR = 31.4; N = int(SR * DUR)
rng = np.random.default_rng(11)
def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai); return e * np.exp(-np.arange(n) / SR / max(r, 1e-4))
def add(buf, x, s, g=1.0):
    i = int(s * SR)
    if i < 0: x = x[-i:]; i = 0
    k = min(len(x), len(buf) - i)
    if k > 0: buf[i:i + k] += x[:k] * g
def lp(x, fc): a = np.exp(-2 * np.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, shape='exp'):
    u = t_(d) / d; f = f0 * (f1 / f0) ** u if shape == 'exp' else f0 + (f1 - f0) * u
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def saw(f, d):
    tt = t_(d); return 2 * ((f * tt) % 1) - 1

# ===================== MUSIC: dark tech pulse that builds, drops at the click =====================
BPM = 120; beat = 0.5; mus = np.zeros(N)
def kick(): tt = t_(0.4); return np.sin(2 * np.pi * np.cumsum(45 + 130 * np.exp(-tt * 35)) / SR) * env(len(tt), 0.001, 0.15)
def hat(o=False): d = 0.12 if o else 0.05; return bp(noise(d), 8000, 16000) * env(int(d * SR), 0.001, 0.04 if o else 0.012)
def snare(): d = 0.25; return bp(noise(d), 1200, 7000) * env(int(d * SR), 0.001, 0.06) + np.sin(2 * np.pi * 190 * t_(d)) * env(int(d * SR), 0.001, 0.04) * 0.5
def pluckSaw(f, d=0.22, cut=2500):
    x = saw(f, d) + saw(f * 1.006, d); return lp(x, cut) * env(int(d * SR), 0.002, d * 0.35)
def padChord(ms, d):
    x = np.zeros(int(d * SR)); tt = t_(d)
    for m in ms:
        for det in (-0.15, 0.15): x += saw(mtof(m) * (1 + det / 100), d)
    x = lp(x, 1400) / (len(ms) * 2); e = np.minimum(1, tt / 0.6) * np.minimum(1, (d - tt) / 0.4); return x * e
CH = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 55]]   # Am F G Em
bar = 2.0
for b in range(16):
    t0 = b * bar
    if t0 >= DUR: break
    ch = CH[b % 4]
    inten = 0.3 if t0 < 3.7 else 0.6 if t0 < 12 else 0.8 if t0 < 26.4 else 1.0
    if t0 < 28.8: add(mus, padChord([m + 12 for m in ch], bar + 0.4), t0, 0.35)
    for k in range(8):  # 8th-note bass pulse
        bt = t0 + k * 0.25
        if bt >= 28.7 and bt < 29.8: continue
        add(mus, pluckSaw(mtof(ch[0] - 12), 0.2, 600 + 900 * inten), bt, 0.5)
    for k in range(16):  # 16th arp
        at = t0 + k * 0.125
        if at < 3.7 or (28.7 <= at < 29.8): continue
        m = ch[[0, 2, 3, 1, 2, 3, 0, 3][k % 8]] + 24
        add(mus, pluckSaw(mtof(m), 0.12, 3500), at, 0.12 * inten)
    for k in range(4):  # drums
        bt = t0 + k * beat
        if bt < 1.6 or (28.7 <= bt < 29.8): continue
        if bt >= 3.7 or k == 0: add(mus, kick(), bt, 0.7)
        if k % 2 == 1 and bt >= 6.4: add(mus, snare(), bt, 0.25 * inten)
        add(mus, hat(), bt + 0.25, 0.12)
        if bt >= 12: add(mus, hat(), bt + 0.125, 0.07); add(mus, hat(), bt + 0.375, 0.07)
# outro chord after the CTA glitch
add(mus, padChord([57, 64, 69, 72, 76], 1.8), 29.6, 0.6)
mus = np.tanh(mus * 1.3)

# ===================== SFX =====================
fx = np.zeros(N)
def whoosh(d=0.45, up=True):
    n = int(d * SR); x = noise(d); y = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        u = i / n; fc = 300 + 4000 * (u if up else 1 - u)
        seg = x[i:i + blk]; y[i:i + len(seg)] = bp(x[max(0, i - 2048):i + blk], fc * 0.6, fc * 1.6)[-len(seg):]
    return y * np.sin(np.pi * np.arange(n) / n) ** 2
def boom(d=1.2, f=45):
    tt = t_(d); return np.sin(2 * np.pi * np.cumsum(f + 90 * np.exp(-tt * 20)) / SR) * env(len(tt), 0.002, 0.45)
def shutter():
    x = np.zeros(int(0.25 * SR))
    for s, g in ((0.0, 1.0), (0.07, 0.8)):
        c = bp(noise(0.05), 1500, 12000) * env(int(0.05 * SR), 0.0005, 0.008) + np.sin(2 * np.pi * 2400 * t_(0.05)) * env(int(0.05 * SR), 0.0005, 0.004) * 0.5
        add(x, c * g, s)
    return x
def click(f=3000): d = 0.06; return (bp(noise(d), 2000, 14000) * 0.7 + np.sin(2 * np.pi * f * t_(d))) * env(int(d * SR), 0.0003, 0.006)
def tick(f=2200): d = 0.03; return np.sin(2 * np.pi * f * t_(d)) * env(int(d * SR), 0.0003, 0.006) + bp(noise(d), 4000, 12000) * env(int(d * SR), 0.0002, 0.003) * 0.5
def servo(d, f0=180, f1=420):
    tt = t_(d); f = np.linspace(f0, f1, len(tt)); f = f + 25 * np.sin(2 * np.pi * 40 * tt)
    ph = np.cumsum(f) / SR
    x = np.sign(np.sin(2 * np.pi * ph)) * 0.6 + np.sin(2 * np.pi * 2 * ph) * 0.4 + bp(noise(d), 1500, 5000) * 0.15
    x = lp(x, 3500); e = np.minimum(1, tt / 0.02) * np.minimum(1, (d - tt) / 0.04)
    return x * e
def zap(f0, f1, d): x = sweep(f0, f1, d); return np.sign(x) * np.abs(x) ** 0.5 * env(int(d * SR), 0.005, d * 0.6)
def shimmer(d):
    x = np.zeros(int(d * SR)); tt = t_(d)
    for f in (2093, 2637, 3136, 4186, 5274): x += np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(3, 7) * tt))
    return x / 5 * np.minimum(1, tt / 0.3) * np.minimum(1, (d - tt) / 0.5)
def hum(d, f=100): tt = t_(d); return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2 * f * tt) + 0.25 * np.sign(np.sin(2 * np.pi * 3 * f * tt))) * np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.3)
def glitch(d=0.35):
    n = int(d * SR); x = np.zeros(n); i = 0
    while i < n:
        L = int(rng.uniform(0.008, 0.04) * SR); kind = rng.integers(0, 3)
        seg = (np.sign(np.sin(2 * np.pi * rng.uniform(200, 3000) * t_(L / SR))) if kind == 0 else bp(noise(L / SR), 500, 9000) * 2 if kind == 1 else np.zeros(L))
        x[i:i + L] = seg[:max(0, min(L, n - i))]; i += L
    return x * 0.6

# hook: low riser in the macro, bass impact + shutter on the focus snap
add(fx, sweep(40, 90, 1.6) * np.linspace(0, 1, int(1.6 * SR)) ** 2, 0.0, 0.5)
add(fx, shimmer(1.6), 0.0, 0.12)
add(fx, whoosh(0.9), 1.4, 0.5)
add(fx, boom(1.5, 40), 2.75, 1.0)
add(fx, shutter(), 2.75, 0.9)
# explode: whoosh + mechanical rattle of parts separating
add(fx, whoosh(0.5), 3.55, 0.5)
add(fx, boom(0.6, 70), 4.1, 0.5)
for k in range(12): add(fx, click(rng.uniform(1500, 4000)), 4.1 + k * 0.09 + rng.uniform(0, 0.03), 0.35)
add(fx, whoosh(1.4, False), 4.2, 0.35)
# curiosity loop: rising electronic ticking from the reveal up to the coil
t = 3.9
while t < 12.1:
    u = (t - 3.9) / 8.2; add(fx, tick(1800 + 1400 * u), t, 0.18 + 0.2 * u); t += 0.25 - 0.13 * u
# lenses: glassy shimmer as the light passes
add(fx, whoosh(0.45), 6.2, 0.45)
add(fx, shimmer(3.0), 6.7, 0.35)
add(fx, sweep(600, 2400, 1.3) * env(int(1.3 * SR), 0.2, 0.8), 6.9, 0.08)
# "never change shape": squish + wrong buzzer + X slash
add(fx, whoosh(0.4), 9.7, 0.4)
add(fx, lp(sweep(300, 120, 0.5), 900) * env(int(0.5 * SR), 0.01, 0.3), 10.2, 0.35)
bz = np.sign(np.sin(2 * np.pi * 110 * t_(0.35))) * env(int(0.35 * SR), 0.005, 0.25); add(fx, lp(bz, 1600), 10.65, 0.35)
add(fx, whoosh(0.25), 10.65, 0.35)
# coil + magnets: can lifts off, magnetic hum swells
add(fx, whoosh(0.45), 11.95, 0.45)
add(fx, click(1200), 12.15, 0.5); add(fx, whoosh(0.7), 12.2, 0.35)
add(fx, hum(3.0, 98) * np.linspace(0.3, 1, int(3.0 * SR)), 12.4, 0.12)
add(fx, shimmer(1.5), 13.75, 0.12)
# current on + mechanical servo moves (matched to the animation's steps)
add(fx, zap(200, 3000, 0.35), 15.2, 0.3)
add(fx, hum(6.0, 120), 15.2, 0.08)
steps = [0.5, 1.5, 2.4, 3.3, 4.2, 5.1]; targets = [1, -0.8, 0.6, -0.5, 0.9, 0.2]; prev = 0
for ts, tg in zip(steps, targets):
    up = tg > prev; add(fx, servo(0.24, 220 if up else 420, 460 if up else 200), 15.2 + ts - 0.03, 0.4)
    add(fx, click(2600), 15.2 + ts + 0.2, 0.25); prev = tg
add(fx, whoosh(0.4), 18.15, 0.35)
# phase detection: ticking speeds up as the two humps slide together, chime when lined up
add(fx, whoosh(0.45), 21.0, 0.45)
t = 21.4
while t < 23.75:
    u = (t - 21.4) / 2.35; add(fx, tick(1500 + 1800 * u), t, 0.25 + 0.15 * u); t += 0.2 - 0.14 * u
for k, m in enumerate((84, 88, 91)): add(fx, np.sin(2 * np.pi * mtof(m) * t_(0.5)) * env(int(0.5 * SR), 0.002, 0.15), 23.8 + k * 0.06, 0.2)
# rays converge: servo glide hunting focus, then sharp click + satisfying impact
add(fx, whoosh(0.45), 24.7, 0.45)
add(fx, servo(1.4, 300, 520), 24.95, 0.3)
add(fx, sweep(200, 1800, 1.45) * np.linspace(0, 1, int(1.45 * SR)) ** 2, 24.95, 0.12)
add(fx, click(3500), 26.4, 1.0); add(fx, shutter(), 26.4, 0.8)
add(fx, boom(1.4, 42), 26.4, 0.95)
# photo snaps sharp on screen
add(fx, whoosh(0.35), 26.75, 0.35)
add(fx, click(2800), 27.6, 0.7); add(fx, boom(0.8, 60), 27.6, 0.55)
add(fx, bp(noise(0.3), 3000, 12000) * env(int(0.3 * SR), 0.001, 0.08), 27.6, 0.25)
# CTA: glitch transition, parts snap back together, logo glitch, impact
add(fx, glitch(0.3), 28.8, 0.6)
for k in range(8): add(fx, click(1800 + k * 250), 28.95 + k * 0.1, 0.4)
add(fx, boom(1.2, 45), 29.8, 0.8); add(fx, shutter(), 29.8, 0.4)
add(fx, glitch(0.25), 29.85, 0.45)
add(fx, shimmer(1.4), 29.9, 0.15)

# ===================== MIX =====================
vo, sr = sf.read('audio/vo.wav')
if vo.ndim > 1: vo = vo.mean(1)
if sr != SR:
    from scipy.signal import resample_poly
    vo = resample_poly(vo, SR, sr)
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]; v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
e = lp(np.abs(v), 6); e = e / (e.max() + 1e-9); duck = 1 - 0.6 * np.clip(e * 3, 0, 1)
fx = fx / (np.max(np.abs(fx)) + 1e-9); m = mus / (np.max(np.abs(mus)) + 1e-9)
out = v + m * 0.22 * duck + fx * 0.5
out = np.tanh(out * 1.1) / np.tanh(1.1)
fo = int(0.4 * SR); out[-fo:] *= np.linspace(1, 0, fo)
sf.write('audio/music.wav', m * 0.8, SR); sf.write('audio/sfx.wav', fx * 0.8, SR); sf.write('audio/mix.wav', out, SR)
print('mix ok', len(out) / SR)
