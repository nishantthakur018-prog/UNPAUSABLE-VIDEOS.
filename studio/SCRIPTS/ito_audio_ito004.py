"""ITO004 TV remote: original 120 BPM groove + SFX synced to the Three.js timeline (presses, IR pulses, TV on). 45 s, 30 fps."""
import os, numpy as np
from scipy.io import wavfile
import ito_audio as A
import ito_audio_s01 as S
SR = A.SR; DUR = 45.0; N = int(SR * DUR)
def sec(f): return (f - 1) / 30
def music():
    m = np.zeros(N)
    S.groove(m, 0.0, sec(121), lead=True)
    seg = np.zeros(int(SR * 1.2)); S.groove(seg, 0, 1.2, lead=True); S.add(m, S.tape_stop(seg) * .9, sec(121))
    for s in np.arange(sec(136), sec(240), S.BEAT * 2): S.add(m, S.kick() * .7, s)
    S.pad(m, sec(130), sec(242), .14, 600)
    g = np.zeros(N); S.groove(g, sec(241), sec(395), snare_on=False, hats=8); m += A.lp(g, 1800)
    S.groove(m, sec(415), sec(540), hats=8)
    S.groove(m, sec(541), sec(840), hats=16, lead=True, vol=.9)
    S.pad(m, sec(841), sec(940), .16, 700)                       # eye view: almost silent, just a pad
    for s in np.arange(sec(841), sec(940), S.BEAT * 2): S.add(m, S.kick() * .5, s)
    S.groove(m, sec(941), sec(1080), hats=8, lead=True)
    S.groove(m, sec(1081), sec(1185), snare_on=False, hats=8, vol=.8)
    S.groove(m, sec(1188), sec(1260), hats=16, lead=True)
    S.groove(m, sec(1261), DUR, lead=True)
    return m
SFX = [(20, "bigclick", 0), (21, "impact", -4), (70, "mclick", -2), (121, "whoosh_up", -4), (121, "impact", -6), (150, "creak", -8), (200, "swish", -8),
       (241, "badge", -4), (400, "bigclick", 0), (400, "impact", -2), (401, "zap", -6), (478, "mclick", -2), (479, "zap", -10), (516, "mclick", -2), (517, "zap", -10),
       (541, "badge", -4), (841, "badge", -4), (870, "mclick", -3), (941, "impact", -6), (960, "mclick", -3), (1010, "mclick", -3),
       (1081, "badge", -4), (1170, "riser", -8), (1188, "impact", -1), (1189, "confirm", -6), (1233, "blip", -4), (1261, "impact", -3), (1300, "bigclick", -1)]
if __name__ == "__main__":
    import json
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    info = json.load(open(os.path.join(root, "RENDERS/frames_ito004/an_1.json")))
    L = S.lib(); m = music() * 10 ** (-9 / 20); sfx = np.zeros(N)
    for f, name, db in SFX: S.add(sfx, L[name] * 10 ** (db / 20), sec(f))
    # IR pulses: tiny high "pew" per flash (silent in the eye-view chapter = you can't see OR hear it)
    tt = A.t(.035); pew = A.norm(A.sq(1, np.cumsum(3200 - 1500 * tt / .035) / SR) * A.env(len(tt), .001, .01), .5)
    em = [int(k) for k in range(1, 1351) if False]
    EM = []
    for p in (20, 70, 960, 1010, 1300):
        for d in (2, 4, 6, 9, 11, 14, 16, 19): EM.append(p + d)
    for b in range(641, 835, 24):
        for d in (0, 2, 5, 7, 9, 12, 14, 17): EM.append(b + d)
    for b in (1090, 1170, 1215):
        for d in (0, 2, 5, 7, 9, 12, 14, 17): EM.append(b + d)
    for f in EM: S.add(sfx, pew * 10 ** (-12 / 20), sec(f))
    out = m + sfx; out = out / np.max(np.abs(out)); out = np.tanh(out * 3.0) / np.tanh(3.0) * .75
    wavfile.write(os.path.join(root, "RENDERS/ito004_mix.wav"), SR, (np.stack([out, out], 1) * 32767).astype(np.int16)); print("ok", len(out) / SR)
