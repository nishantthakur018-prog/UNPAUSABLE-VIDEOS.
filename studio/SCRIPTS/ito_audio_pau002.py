"""PAU002 glass filling: pour (rising pitch as the air column shrinks), ticking clock, riser, splash, jingle. 20 s, 30 fps."""
import os, numpy as np
from scipy.io import wavfile
import ito_audio as A
SR = A.SR; N = int(SR * 20); rng = np.random.default_rng(9); t = A.t
def sec(f): return (f - 1) / 30
def add(buf, x, s):
    i = int(s * SR); k = min(len(x), len(buf) - i)
    if k > 0 and i >= 0: buf[i:i + k] += x[:k]
m = np.zeros(N)
# continuous pour: noise through a resonant band whose centre rises as the glass fills (real physics: shorter air column)
end = sec(373) + 0.2; n = int(end * SR); tt = np.arange(n) / SR
noise = rng.standard_normal(n); pour = np.zeros(n); blk = int(SR * 0.05)
for i in range(0, n, blk):
    s = i / SR; u = min(1, max(0, (s - sec(60)) / (sec(361) - sec(60))))
    fc = 380 + 1900 * u ** 1.3
    seg = A.bp(noise[max(0, i - 2000):i + blk], fc * 0.8, fc * 1.25)[-(min(blk, n - i)):]
    pour[i:i + len(seg)] = seg
gurgle = np.sin(2 * np.pi * 7 * tt) * 0.25 + 1
pour = A.norm(pour * gurgle, .35) * np.minimum(1, tt / .3)
add(m, pour, 0)
# bubble plinks while pouring
for k in range(46):
    s = rng.uniform(.3, sec(370)); u = s / sec(361); f0 = 500 + 1400 * u + rng.uniform(-80, 80)
    add(m, A.blip(f0, f0 * 1.5, .05) * .07, s)
# ticking clock, getting faster
f = 60.0
while f < 361:
    add(m, A.tick() * (.25 + .55 * (f - 60) / 300), sec(f)); f += max(5.0, 15 - (f - 60) / 40)
# riser to the overflow
d = sec(373) - sec(150); tt2 = t(d); fr = 180 + 1300 * (tt2 / d) ** 2
add(m, np.sin(2 * np.pi * np.cumsum(fr) / SR) * .11 * (tt2 / d) + A.bp(rng.standard_normal(len(tt2)), 2000, 7000) * .05 * (tt2 / d) ** 2, sec(150))
# SPLASH: low thump + wide noise burst + falling drips
n2 = int(SR * .9); spl = A.bp(rng.standard_normal(n2), 300, 6000) * A.env(n2, .002, .18) + np.sin(2 * np.pi * np.cumsum(160 * np.exp(-t(.9) * 12) + 45) / SR) * A.env(n2, .001, .15) * .8
add(m, A.norm(spl, .95), sec(373))
for k in range(14): fq = rng.uniform(700, 1600); add(m, A.blip(fq, fq * .7, .06) * .14, sec(380) + k * .11 + rng.uniform(0, .05))
for k, fq in enumerate((523, 659, 784, 1046, 1318, 1568)): add(m, A.blip(fq, fq, .08) * .25, sec(392) + k * .07)
add(m, A.whoosh(.5, True) * .3, sec(381))
for k in range(5): add(m, A.blip(880 + 220 * k, 880 + 220 * k, .06) * .15, sec(455) + k * .09)
m = np.tanh(m / np.max(np.abs(m)) * 2.6) / np.tanh(2.6) * .75
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
wavfile.write(os.path.join(root, "RENDERS/pau002_mix.wav"), SR, (np.stack([m, m], 1) * 32767).astype(np.int16)); print("ok")
