"""ITO004b microwave: original 120 BPM groove + SFX synced to the Three.js timeline (start press, magnetron hum, flips, ding). 42 s, 30 fps."""
import os, numpy as np
from scipy.io import wavfile
import ito_audio as A
import ito_audio_s01 as S
SR = A.SR; DUR = 42.0; N = int(SR * DUR)
def sec(f): return (f - 1) / 30
def music():
    m = np.zeros(N)
    S.groove(m, 0.0, sec(121), lead=True)
    seg = np.zeros(int(SR * 1.2)); S.groove(seg, 0, 1.2, lead=True); S.add(m, S.tape_stop(seg) * .9, sec(121))
    for s in np.arange(sec(136), sec(240), S.BEAT * 2): S.add(m, S.kick() * .7, s)
    S.pad(m, sec(130), sec(242), .14, 600)
    S.groove(m, sec(241), sec(480), hats=8, lead=True)
    g = np.zeros(N); S.groove(g, sec(481), sec(650), snare_on=False, hats=8); m += A.lp(g, 1800)
    S.groove(m, sec(651), sec(760), hats=16, lead=True, vol=.9)
    S.groove(m, sec(761), sec(1000), hats=8)
    S.groove(m, sec(1001), sec(1168), snare_on=False, hats=8, vol=.8)
    S.pad(m, sec(1171), sec(1200), .16, 700)
    S.groove(m, sec(1203), DUR, lead=True)
    return m
SFX = [(20, "bigclick", 0), (21, "impact", -4), (21, "blip", -6), (121, "whoosh_up", -4), (121, "impact", -6), (150, "creak", -8), (200, "swish", -8),
       (241, "badge", -4), (270, "zap", -8), (335, "swish", -8), (481, "badge", -4), (651, "riser", -8), (761, "badge", -4), (881, "impact", -6),
       (1001, "badge", -4), (1171, "impact", -3)]
if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    L = S.lib(); m = music() * 10 ** (-9 / 20); sfx = np.zeros(N)
    for f, name, db in SFX: S.add(sfx, L[name] * 10 ** (db / 20), sec(f))
    # magnetron hum while the oven runs (not over the molecule / door close-ups)
    for a, b in ((20, 480), (761, 1000), (1171, 1199)):
        S.add(sfx, A.hum(sec(b) - sec(a)) * 10 ** (-10 / 20), sec(a))
    # molecule flips: tiny tick every field reversal (every 9 frames)
    for f in range(489, 760, 9): S.add(sfx, L["tick"] * 10 ** (-12 / 20), sec(f))
    # DING: bell partials
    tt = A.t(1.6); bell = sum(np.sin(2 * np.pi * fq * tt) * w * np.exp(-tt * d) for fq, w, d in ((1760, 1, 2.2), (3520, .4, 3.5), (4400, .25, 5), (2640, .3, 3)))
    S.add(sfx, A.norm(bell, .8), sec(1200))
    out = m + sfx; out = out / np.max(np.abs(out)); out = np.tanh(out * 3.0) / np.tanh(3.0) * .68
    wavfile.write(os.path.join(root, "RENDERS/ito004b_mix.wav"), SR, (np.stack([out, out], 1) * 32767).astype(np.int16)); print("ok", len(out) / SR)
