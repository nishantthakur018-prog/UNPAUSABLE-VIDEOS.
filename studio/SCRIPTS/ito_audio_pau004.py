"""PAU004 Christmas lights: bell blip per bulb (pitch rises with count), ticks, sleigh-bell shimmer, 24/24 chime, bulb pops + firework, jingle. 20 s, 30 fps."""
import os, json, glob, numpy as np
from scipy.io import wavfile
import ito_audio as A
SR = A.SR; N = int(SR * 20); rng = np.random.default_rng(13); t = A.t
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
INFO = {}
for p in glob.glob(os.path.join(root, "RENDERS/frames_pau004/an_*.json")): INFO.update({int(k): v for k, v in json.load(open(p)).items()})
def sec(f): return (f - 1) / 30
def add(buf, x, s):
    i = int(s * SR); k = min(len(x), len(buf) - i)
    if k > 0 and i >= 0: buf[i:i + k] += x[:k]
m = np.zeros(N)
# a soft blip every time the % goes up; pitch climbs with the % so ears can follow the bar
last = 0
for f in range(2, 373):
    pc = INFO[f]["p"]
    if pc != last and pc <= 24:
        fq = 500 + 40 * pc; add(m, A.blip(fq, fq * 1.12, .045) * (.12 + .10 * pc / 24), sec(f))
    last = pc
# computer hum under everything, data chatter while it loads
add(m, A.hum(sec(373)) * .05, 0)
for s in np.arange(sec(1), sec(361), 0.5):
    nb = int(SR * .12); add(m, A.bp(rng.standard_normal(nb), 6000, 12000) * A.env(nb, .002, .05) * .06, s)
# ticking clock getting faster
f = 60.0
while f < 361:
    add(m, A.tick() * (.22 + .5 * (f - 60) / 300), sec(f)); f += max(5.0, 15 - (f - 60) / 40)
# 100% ding (the 4 perfect frames)
for k, fq in enumerate((1046, 1568)): add(m, A.blip(fq, fq, .14) * .32, sec(361) + k * .06)
# overshoot: error buzz rising
d = sec(373) - sec(365); tt = t(d); add(m, A.sq(220 + 500 * tt / d, tt) * .10 * A.env(len(tt), .005, .05), sec(365))
# riser into the overload
d = sec(373) - sec(150); tt2 = t(d); fr = 180 + 1300 * (tt2 / d) ** 2
add(m, np.sin(2 * np.pi * np.cumsum(fr) / SR) * .10 * (tt2 / d) + A.bp(rng.standard_normal(len(tt2)), 2000, 7000) * .05 * (tt2 / d) ** 2, sec(150))
# OVERLOAD: thump + glass-ish burst + bouncing blocks
n2 = int(SR * .9); crash = A.bp(rng.standard_normal(n2), 400, 9000) * A.env(n2, .002, .2) + np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t(.9) * 12) + 45) / SR) * A.env(n2, .001, .15) * .9
add(m, A.norm(crash, .95), sec(373)); add(m, A.zap() * .4, sec(373))
n3 = int(SR * 1.2); add(m, A.norm(A.bp(rng.standard_normal(n3), 200, 6000) * A.env(n3, .003, .6), .8), sec(395))
for k in range(24): fq = rng.uniform(1500, 3500); add(m, A.blip(fq, fq * .6, .05) * .13, sec(378) + k * .1 + rng.uniform(0, .05))
for k, fq in enumerate((523, 659, 784, 1046, 1318, 1568)): add(m, A.blip(fq, fq, .08) * .25, sec(395) + k * .07)
add(m, A.whoosh(.5, True) * .3, sec(381))
for k in range(5): add(m, A.blip(880 + 220 * k, 880 + 220 * k, .06) * .15, sec(455) + k * .09)
m = np.tanh(m / np.max(np.abs(m)) * 2.6) / np.tanh(2.6) * .75
wavfile.write(os.path.join(root, "RENDERS/pau004_mix.wav"), SR, (np.stack([m, m], 1) * 32767).astype(np.int16)); print("ok")
