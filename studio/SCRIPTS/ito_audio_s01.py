"""S01 gaming mouse - beat-synced original score (120 BPM) + SFX. Music follows the picture:
groove -> tape-stop into half-time slow-mo -> rebuild -> hard stop on the CLICK! -> finale doubling 2/4/8/16 per second
-> impact back to REAL SPEED -> ends in the same groove it starts with (seamless loop)."""
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import ito_audio as A
SR, FPS, DUR, BPM = A.SR, 30, 60.0, 120
BEAT = 60 / BPM; N = int(SR * DUR)
rng = np.random.default_rng(11)
t = A.t
def sec(f): return (f - 1) / FPS

def kick(): tt = t(0.3); f = 150 * np.exp(-tt * 25) + 48; return np.sin(2*np.pi*np.cumsum(f)/SR) * A.env(len(tt), .001, .18)
def snare():
    n = int(SR*.2); return (A.bp(rng.standard_normal(n), 1500, 7000)*.8 + np.sin(2*np.pi*190*t(.2))*.4) * A.env(n, .001, .06)
def hat(o=False): n = int(SR*(.12 if o else .04)); return A.hp(rng.standard_normal(n), 7000) * A.env(n, .001, .05 if o else .012)
def sqr(f, d): return np.sign(np.sin(2*np.pi*f*t(d)))
def note(f, d, vol=.2, lp=2500):
    x = sqr(f, d) * .6 + np.sin(2*np.pi*f*t(d)) * .4
    return A.lp(x, lp) * A.env(len(x), .004, d*.6) * vol

KEY = [110.0, 87.31, 130.81, 98.0]          # A2 F2 C3 G2 (Am F C G)
LEAD = [440, 523.25, 659.25, 587.33, 523.25, 440, 392, 440]
def add(buf, x, s):
    i = int(s * SR); k = min(len(x), len(buf) - i)
    if k > 0 and i >= 0: buf[i:i+k] += x[:k]

def groove(buf, s0, s1, kick_on=True, snare_on=True, hats=8, bass=True, lead=False, vol=1.0):
    b = 0; s = s0
    while s < s1 - 1e-6:
        bar = int(s / (BEAT*4)) % 4; beat = b % 4
        if kick_on: add(buf, kick()*.9*vol, s)
        if snare_on and beat in (1, 3): add(buf, snare()*.5*vol, s)
        if hats:
            for h in range(hats // 4):
                add(buf, hat(h == hats//4 - 1 and beat == 3)*.18*vol, s + h * BEAT / (hats // 4))
        if bass:
            for e in range(2): add(buf, note(KEY[bar], BEAT/2*.95, .22*vol, 900), s + e*BEAT/2)
        if lead:
            add(buf, note(LEAD[(int(s/BEAT)) % 8]*1.0, BEAT*.8, .07*vol, 3500), s)
        s += BEAT; b += 1

def pad(buf, s0, s1, vol=.12, lp=800):
    d = s1 - s0; tt = t(d)
    x = sum(np.sin(2*np.pi*f*tt) + .4*np.sin(2*np.pi*f*2.01*tt) for f in (110, 130.81, 164.81))
    add(buf, A.lp(x, lp) * np.minimum(1, np.minimum(tt/.4, (d-tt)/.4)) * vol, s0)

def tape_stop(x):   # pitch + speed fall to zero, like a turntable stopping
    n = len(x); idx = np.cumsum(np.linspace(1, 0, n)); idx = idx[idx < n - 1]
    return np.interp(idx, np.arange(n), x) * np.linspace(1, 0.2, len(idx))

def music():
    m = np.zeros(N)
    groove(m, 0.0, sec(121), lead=True)                         # 0-4 s hook groove
    seg = np.zeros(int(SR*1.2)); groove(seg, 0, 1.2, lead=True)  # tape-stop on the whip into slow-mo
    add(m, tape_stop(seg)*.9, sec(121))
    # 4.5-8 s slow-mo: half-time heartbeat kick + dark pad + sub
    for s in np.arange(sec(136), sec(240), BEAT*2): add(m, kick()*.7, s)
    pad(m, sec(130), sec(242), .14, 600)
    # ch1 8-20 s: groove comes back filtered; shutter = 16th hats
    g = np.zeros(N); groove(g, sec(241), sec(600), snare_on=False, hats=16, lead=False)
    m += A.lp(g, 2500)
    # ch2 20-32 s: full groove, but HARD STOP for one beat on the big CLICK (24.0 s)
    groove(m, sec(601), sec(718), hats=8)
    groove(m, sec(735), sec(960), hats=8, lead=True)
    # ch3 32-42 s: lighter groove
    groove(m, sec(961), sec(1260), snare_on=False, hats=8, vol=.85)
    # finale 42-52 s: hats double every 2.5 s with the clicks (2/4/8/16 per second)
    for i, hats in enumerate((4, 8, 16, 32)):
        s0 = sec(1265) + i*2.5; groove(m, s0, s0 + 2.5, hats=min(hats, 16), lead=(i >= 2), vol=.8 + .1*i)
        if hats == 32:
            for s in np.arange(s0, s0+2.5, BEAT/8): add(m, hat()*.12, s)
    # 52-60 s: back to REAL SPEED: same groove as the opening (loops cleanly into frame 1)
    groove(m, sec(1561), DUR, lead=True)
    return m

SFX = [  # frame, sound, dB
    (8, "impact", -3), (40, "swish", -8), (59, "mclick", 0), (60, "pew", -6),
    (121, "impact", -6), (125, "whoosh_up", -4), (240, "impact", -6), (241, "badge", -4),
    (420, "blip", -6), (480, "blip", -6), (540, "confirm", -10),
    (601, "badge", -4), (660, "creak", -6), (720, "bigclick", 0), (720, "impact", -2), (866, "mclick", -2), (909, "mclick", -2),
    (961, "badge", -4), (1261, "badge", -4), (1255, "riser", -4), (1561, "impact", 0), (1590, "whoosh_down", -6),
    (1700, "mclick", 0), (1740, "impact", -4),
]
def lib():
    L = dict(A.LIB)
    tt = t(.6); L["impact"] = A.norm(np.sin(2*np.pi*np.cumsum(70*np.exp(-tt*6)+35)/SR)*A.env(len(tt), .001, .25) + A.lp(rng.standard_normal(len(tt)), 900)*A.env(len(tt), .001, .05), .9)
    n = int(SR*.03); L["mclick"] = A.norm(A.hp(rng.standard_normal(n), 2500)*A.env(n, .0003, .003), .8)
    n = int(SR*.06); L["bigclick"] = A.norm(A.hp(rng.standard_normal(n), 1800)*A.env(n, .0003, .008) + np.sin(2*np.pi*2400*t(.06))*A.env(n, .0005, .02)*.5, .95)
    tt = t(.15); L["pew"] = A.norm(A.sq(1, np.cumsum(1800*np.exp(-tt*20)+300)/SR)*A.env(len(tt), .001, .06), .5)
    L["swish"] = A.whoosh(.25, True)
    L["badge"] = A.norm(np.concatenate([A.blip(660, 990, .09), A.blip(990, 1320, .09)]), .6)
    n = int(SR*.4); L["creak"] = A.norm(A.bp(rng.standard_normal(n), 300, 900)*np.sin(np.pi*np.arange(n)/n), .3)
    n = int(SR*.02); L["shutter"] = A.norm(A.hp(rng.standard_normal(n), 5000)*A.env(n, .0003, .003), .4)
    n = int(SR*.03); L["tick"] = A.norm(A.bp(rng.standard_normal(n), 2500, 8000)*A.env(n, .0003, .004), .6)
    return L

def mix(extra=None):
    L = lib(); m = music() * 10 ** (-9 / 20)
    sfx = np.zeros(N)
    for f, name, db in SFX: add(sfx, L[name] * 10 ** (db/20), sec(f))
    if extra:
        for f in extra.get("clicks", []): add(sfx, L["mclick"] * (10 ** (-6/20)), sec(f))
        for f in extra.get("steps", []): add(sfx, L["tick"] * (10 ** (-8/20)), sec(f))
    for f in range(300, 600, 8): add(sfx, L["shutter"] * (10 ** (-14/20)), sec(f))
    out = m + sfx
    # duck the music under the slow-mo text and leave the silence after the CLICK! clean
    out = out / np.max(np.abs(out))
    out = np.tanh(out * 3.0) / np.tanh(3.0)          # loudness for phones: gentle saturation-limiter
    return out * 0.75

if __name__ == "__main__":
    import json
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    ex = json.load(open(os.path.join(root, "RENDERS/labels_s01.json")))["extra"]
    clicks, steps, pc, ps = [], [], 0, 0
    for f in range(1, 1801):
        v = ex.get(str(f))
        if not v: continue
        if v["clicks"] > pc and f not in (59, 720, 866, 909, 1700): clicks.append(f)
        if v["steps"] > ps: steps.append(f)
        pc, ps = v["clicks"], v["steps"]
    m = mix({"clicks": clicks, "steps": steps})
    wavfile.write(os.path.join(root, "RENDERS/s01_mix.wav"), SR, (np.stack([m, m], 1) * 32767).astype(np.int16))
    print("S01 audio done", len(clicks), "finale clicks", len(steps), "wheel steps")
