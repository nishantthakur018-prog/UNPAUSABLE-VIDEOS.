"""PAUSE001 balloon: tension audio (pumps, ticking clock, riser, pop, jingle). 20 s, 30 fps."""
import os, numpy as np
from scipy.io import wavfile
import ito_audio as A
SR = A.SR; N = int(SR * 20); rng = np.random.default_rng(5); t = A.t
def sec(f): return (f - 1) / 30
def add(buf, x, s):
    i = int(s * SR); k = min(len(x), len(buf) - i)
    if k > 0 and i >= 0: buf[i:i + k] += x[:k]
m = np.zeros(N)
# pumps: air burst every 18 frames, pitch rising with size
for i, f in enumerate(range(70, 356, 18)):
    n = int(SR * .22); x = A.bp(rng.standard_normal(n), 600 + i * 70, 3500 + i * 120) * A.env(n, .004, .07)
    add(m, A.norm(x, .5), sec(f)); 
    tt = t(.18); add(m, np.sin(2 * np.pi * np.cumsum(140 + i * 9 + 60 * np.exp(-tt * 20)) / SR) * A.env(len(tt), .002, .06) * .35, sec(f))
# ticking clock, getting faster
f = 60.0; gap = 15.0
while f < 361:
    add(m, A.tick() * (.25 + .55 * (f - 60) / 300), sec(f)); gap = max(5.0, 15 - (f - 60) / 40); f += gap
# stretching-rubber riser (up to the pop)
d = sec(373) - sec(150); tt = t(d); fr = 180 + 1300 * (tt / d) ** 2
riser = np.sin(2 * np.pi * np.cumsum(fr) / SR) * .12 * (tt / d) + A.bp(rng.standard_normal(len(tt)), 2000, 7000) * .06 * (tt / d) ** 2
add(m, riser, sec(150))
# POP + shards + sparkle jingle + whoosh
n = int(SR * .5); pop = A.hp(rng.standard_normal(n), 800) * A.env(n, .0003, .05) + np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t(.5) * 30) + 50) / SR) * A.env(n, .001, .12) * .7
add(m, A.norm(pop, .95), sec(373))
for k, fq in enumerate((523, 659, 784, 1046, 1318, 1568)): add(m, A.blip(fq, fq, .08) * .25, sec(392) + k * .07)
add(m, A.whoosh(.5, True) * .3, sec(381))
for k in range(5): add(m, A.blip(880 + 220 * k, 880 + 220 * k, .06) * .15, sec(455) + k * .09)
m = np.tanh(m / np.max(np.abs(m)) * 2.6) / np.tanh(2.6) * .75
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
wavfile.write(os.path.join(root, "RENDERS/pause_mix.wav"), SR, (np.stack([m, m], 1) * 32767).astype(np.int16)); print("ok")
