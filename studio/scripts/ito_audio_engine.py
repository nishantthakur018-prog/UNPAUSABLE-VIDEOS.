"""V12 engine explainer audio: music bed + SFX synced to the real firing events (read from the render anchors) + rev tone."""
import os, json, numpy as np
from scipy.io import wavfile
import ito_audio as A
import ito_audio_s01 as S
SR = A.SR; N = int(SR * 60); rng = np.random.default_rng(21); t = A.t
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FR = os.path.join(root, "RENDERS/frames_engine"); INFO = {}
for fn in ("an_1.json", "an_901.json"): INFO.update({int(k): v for k, v in json.load(open(os.path.join(FR, fn))).items()})
sec = lambda f: (f - 1) / 30
add = S.add
def bang(big=True):
    n = int(SR * (.45 if big else .22)); tt = t(n / SR)
    low = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 18) + 42) / SR) * A.env(n, .0005, .22 if big else .1)
    crack = A.hp(rng.standard_normal(n), 900) * A.env(n, .0003, .05 if big else .025)
    return A.norm(low * .9 + crack * .5, .95 if big else .6)
def pff():
    n = int(SR * .22); return A.norm(A.bp(rng.standard_normal(n), 500, 2600) * A.env(n, .01, .12), .4)
def sss():
    n = int(SR * .3); return A.norm(A.bp(rng.standard_normal(n), 1500, 6000) * A.env(n, .02, .18), .35)
m = np.zeros(N); L = S.lib()
# ---- music bed
S.groove(m, 0.0, sec(59), lead=True, vol=.9)
for s in np.arange(sec(91), sec(331), S.BEAT * 2): add(m, S.kick() * .5, s)
S.pad(m, sec(91), sec(331), .12, 600)
S.groove(m, sec(331), sec(571), snare_on=False, hats=8, vol=.7)
S.groove(m, sec(571), sec(1141), hats=8, lead=True, vol=.75)
S.groove(m, sec(1141), sec(1501), hats=16, lead=True, vol=.85)
S.groove(m, sec(1501), sec(1651), hats=16, lead=True, vol=1.0)
S.groove(m, sec(1651), 60.0, lead=True, vol=.85)
m *= 10 ** (-11 / 20)
sf = np.zeros(N)
# ---- event SFX from the real geometry
for f in range(2, 1801):
    a, b = INFO[f - 1], INFO[f]
    if b["hero"] and 92 <= f <= 570:
        p0, p1 = a["thH"] % 720, b["thH"] % 720
        for ang, name, g in ((0, "bang", 0), (180, "sss", -6), (360, "pff", -6)):
            if (p1 < p0) if ang == 0 else (p0 < ang <= p1):
                if name == "bang": add(sf, bang(True), sec(f)); add(sf, A.zap() * .35, sec(f) - .06)
                elif name == "sss": add(sf, sss() * 10 ** (g / 20), sec(f))
                else: add(sf, pff() * 10 ** (g / 20), sec(f))
    elif not b["hero"] and b["spd"] <= 6.5:
        if int((b["thV"] - 30) // 60) > int((a["thV"] - 30) // 60): add(sf, bang(False) * (.9 if f > 570 else .6), sec(f))
for f, nm, db in ((61, "impact", 0), (91, "impact", -3), (571, "impact", -3), (60, "riser", -6), (88, "whoosh_up", -4), (545, "riser", -6), (1501, "impact", -2), (1651, "impact", -4), (1141, "whoosh_up", -5)):
    add(sf, L[nm] * 10 ** (db / 20), sec(f))
# ---- rev tone: continuous engine sound whenever the V12 turns fast
spd = np.array([INFO[min(1800, max(1, int(i / SR * 30) + 1))]["spd"] if not INFO[min(1800, max(1, int(i / SR * 30) + 1))]["hero"] else 0 for i in range(N)], dtype=float)
sp_s = np.convolve(spd, np.ones(SR // 10) / (SR // 10), mode="same")
on = np.clip((sp_s - 6.5) / 4, 0, 1); fr = 50 + sp_s * 6.5
ph = np.cumsum(fr) / SR * 2 * np.pi
tone = (np.sin(ph) + .55 * np.sin(2 * ph) + .4 * np.sin(3 * ph) + .3 * np.sin(4 * ph) + .2 * np.sin(6 * ph)) * (1 + .12 * np.sin(ph * 12.0 / 6))
tone = A.lp(tone, 2800) * on * (.18 + .12 * np.clip((sp_s - 10) / 26, 0, 1))
tone += A.bp(rng.standard_normal(N), 800, 5000) * on * .03
out = m + sf * .9 + tone
out = out / np.max(np.abs(out)); out = np.tanh(out * 3.0) / np.tanh(3.0) * .75
wavfile.write(os.path.join(root, "RENDERS/engine_mix.wav"), SR, (np.stack([out, out], 1) * 32767).astype(np.int16)); print("audio ok")
