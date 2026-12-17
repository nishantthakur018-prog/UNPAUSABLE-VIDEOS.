import os, numpy as np
from scipy.io import wavfile
import ito_audio as A
import ito_audio_s01 as S
import ito_map40 as M
import ito_audio_engine as X   # reuses bang/pff/sss (note: importing runs the 60 s build once; cheap)
IE, IH = M.load_info()
SR = A.SR; NF = M.NF; DUR = NF / 30; N = int(SR * DUR); sec = lambda n: (n - 1) / 30
rng = np.random.default_rng(31); add = S.add; L = S.lib()
def inf(n):
    k, s, c = M.MAP[n - 1]; i = (IH if k == "H" else IE)[s]; return k, i, c
m = np.zeros(N)
S.groove(m, 0, sec(121), lead=True, vol=.9)
for s in np.arange(sec(121), sec(361), S.BEAT * 2): add(m, S.kick() * .5, s)
S.pad(m, sec(121), sec(361), .12, 600)
S.groove(m, sec(361), sec(481), snare_on=False, hats=8, vol=.7)
S.groove(m, sec(481), sec(731), hats=8, lead=True, vol=.75)
S.groove(m, sec(731), sec(1091), hats=16, lead=True, vol=.9)
S.groove(m, sec(1091), DUR, lead=True, vol=.85)
m *= 10 ** (-11 / 20); sf = np.zeros(N); spd = np.zeros(NF + 1)
for n in range(1, NF + 1):
    k, b, c = inf(n)
    if k == "E" and b["hero"] is False: spd[n] = b["spd"]
    elif k == "H": spd[n] = b["spd"]
    if n < 2 or not c: continue
    _, a, _ = inf(n - 1)
    if k == "E" and b["hero"]:
        p0, p1 = a["thH"] % 720, b["thH"] % 720
        if p1 < p0: add(sf, X.bang(True), sec(n)); add(sf, A.zap() * .35, sec(n) - .06)
        if p0 < 180 <= p1: add(sf, X.sss() * .5, sec(n))
        if p0 < 360 <= p1: add(sf, X.pff() * .5, sec(n))
    elif b["spd"] <= 6.5 and int((b["thV"] - 30) // 60) > int((a["thV"] - 30) // 60): add(sf, X.bang(False) * .8, sec(n))
for n, nm, db in ((1, "whoosh_up", -3), (46, "riser", -4), (48, "impact", 0), (48, "bigclick", -6), (121, "impact", -3), (481, "impact", -3), (611, "impact", -5), (731, "whoosh_up", -5), (1091, "impact", -4)):
    add(sf, L[nm] * 10 ** (db / 20), sec(n))
add(sf, A.zap() * .6, sec(48))
sp = np.repeat(spd[1:], SR // 30 + 1)[:N]; sp = np.pad(sp, (0, max(0, N - len(sp))), mode="edge")
sp_s = np.convolve(sp, np.ones(SR // 10) / (SR // 10), mode="same")
on = np.clip((sp_s - 6.5) / 4, 0, 1); fr = 50 + sp_s * 6.5; ph = np.cumsum(fr) / SR * 2 * np.pi
tone = (np.sin(ph) + .55 * np.sin(2 * ph) + .4 * np.sin(3 * ph) + .3 * np.sin(4 * ph) + .2 * np.sin(6 * ph))
tone = A.lp(tone, 2800) * on * (.18 + .12 * np.clip((sp_s - 10) / 26, 0, 1)) + A.bp(rng.standard_normal(N), 800, 5000) * on * .03
out = m + sf * .9 + tone; out = out / np.max(np.abs(out)); out = np.tanh(out * 3.0) / np.tanh(3.0) * .75
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
wavfile.write(os.path.join(root, "RENDERS/engine40_mix.wav"), SR, (np.stack([out, out], 1) * 32767).astype(np.int16)); print("audio40 ok", NF, DUR)
