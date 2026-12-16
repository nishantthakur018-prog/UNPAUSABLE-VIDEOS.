"""
INSIDE THE OBJECT - original procedural sound library + music + Ep001 mix.
Everything here is synthesised from scratch (no samples) -> 100% owned, no licence issues.
Run:  python3 ito_audio.py      (needs numpy + scipy)
Outputs: ../SOUND_EFFECTS/*.wav, ../BACKGROUND_MUSIC/ito_theme_01.wav, ../RENDERS/ito001_mix.wav
"""
import numpy as np, os
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(HERE, "..", "SOUND_EFFECTS"); MUS_DIR = os.path.join(HERE, "..", "BACKGROUND_MUSIC")
rng = np.random.default_rng(7)

def t(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.002, r=0.1):
    x = np.arange(n) / SR
    return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / max(r, 1e-4))
def bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)
def lp(x, f):
    b, a = butter(2, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f):
    b, a = butter(2, f / (SR / 2), "high"); return lfilter(b, a, x)
def norm(x, peak=0.9): return x / (np.max(np.abs(x)) + 1e-9) * peak
def sq(f, tt): return np.sign(np.sin(2 * np.pi * f * tt))

# ------------------------------------------------------------------ SFX
def click():          # plastic button click: 2 transients
    n = int(SR * 0.08); x = np.zeros(n)
    for off, g in ((0, 1.0), (0.012, 0.6)):
        i = int(off * SR); m = n - i
        x[i:] += g * bp(rng.standard_normal(m), 1800, 6500) * env(m, 0.0005, 0.006)
    return norm(x)
def tick():           # small mechanical tick
    n = int(SR * 0.05); return norm(bp(rng.standard_normal(n), 2500, 9000) * env(n, 0.0003, 0.004), 0.7)
def blip(f0=880, f1=1320, d=0.12):  # arcade blip with pitch jump
    tt = t(d); f = np.where(tt < d / 2, f0, f1)
    return norm(sq(1, np.cumsum(f) / SR) * env(len(tt), 0.002, d / 2.5), 0.5)
def appear():         # rising arpeggio
    return np.concatenate([blip(f, f, 0.07) for f in (523, 659, 784, 1046)])
def whoosh(d=0.7, up=True):
    tt = t(d); n = len(tt); x = rng.standard_normal(n)
    cut = np.linspace(400, 5000, n) if up else np.linspace(5000, 400, n)
    y = np.zeros(n); blk = 512
    for i in range(0, n, blk):
        y[i:i + blk] = bp(x[i:i + blk + 2048], max(200, cut[i] * 0.5), min(SR / 2 - 100, cut[i] * 1.5))[:len(y[i:i + blk])]
    shape = np.sin(np.pi * tt / d) ** 2
    return norm(y * shape, 0.6)
def thump():
    tt = t(0.35); f = 120 * np.exp(-tt * 18) + 45
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.001, 0.12), 0.9)
def snap():           # magnetic snap: thump + click + metallic ring
    tt = t(0.4); ring = np.sin(2 * np.pi * 2300 * tt) * env(len(tt), 0.001, 0.05) * 0.3
    x = ring.copy(); x[:len(thump())] += thump()[:len(x)] * 0.8; x[:len(click())] += click() * 0.6
    return norm(x)
def scan(d=1.0):      # scanning sweep
    tt = t(d); f = 600 + 1800 * (tt / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * tt))
    return norm(tone * np.sin(np.pi * tt / d), 0.45)
def data_chatter(d=1.2):
    out = []
    while sum(len(o) for o in out) < d * SR:
        f = rng.choice([1200, 1600, 2000, 2400, 3200]); out.append(blip(f, f, 0.03)); out.append(np.zeros(int(SR * 0.015)))
    return norm(np.concatenate(out)[: int(d * SR)], 0.35)
def motor(d=5.0):     # ERM motor: buzzy hum + wobble from off-centre weight
    tt = t(d); f = 70 + 40 * np.minimum(1, tt / 0.6)
    ph = np.cumsum(f) / SR
    x = sq(1, ph) * 0.5 + np.sin(2 * np.pi * ph * 2) * 0.5
    x *= 0.65 + 0.35 * np.sin(2 * np.pi * 9 * tt)
    x = lp(x, 900); fade = np.minimum(1, np.minimum(tt / 0.3, (d - tt) / 0.4))
    return norm(x * fade, 0.7)
def wiper(d=0.4):     # potentiometer wiper scratch
    n = int(SR * d); return norm(bp(rng.standard_normal(n), 3000, 7000) * np.sin(np.pi * np.arange(n) / n) * 0.3, 0.25)
def riser(d=1.5):
    tt = t(d); f = 200 * 2 ** (3 * tt / d)
    x = sq(1, np.cumsum(f) / SR) * 0.3 + rng.standard_normal(len(tt)) * 0.3
    return norm(lp(x, 4000) * (tt / d) ** 2, 0.5)
def confirm():        # retro confirmation jingle
    notes = [(784, .08), (988, .08), (1175, .08), (1568, .3)]
    return norm(np.concatenate([sq(f, t(d)) * env(int(SR * d), .002, d * .7) for f, d in notes]), 0.45)
def zap():            # electrical contact zap (circuit closes)
    tt = t(0.18); x = sq(1, np.cumsum(1400 + 600 * rng.standard_normal(len(tt)).clip(-1, 1)) / SR) * 0.4
    x += bp(rng.standard_normal(len(tt)), 3000, 9000) * 0.5
    return norm(x * env(len(tt), 0.001, 0.05), 0.5)
def hum(d=4.0):       # electrical hum (battery / power)
    tt = t(d); x = np.sin(2 * np.pi * 100 * tt) + 0.4 * np.sin(2 * np.pi * 200 * tt) + 0.2 * sq(50, tt)
    fade = np.minimum(1, np.minimum(tt / 0.4, (d - tt) / 0.6)); return norm(lp(x, 1200) * fade, 0.4)
def ping(f=1500):     # wireless ring ping
    tt = t(0.5); return norm(np.sin(2 * np.pi * f * tt) * env(len(tt), 0.002, 0.12), 0.4)

LIB = dict(click=click(), tick=tick(), blip=blip(), appear=appear(), whoosh_up=whoosh(0.8, True),
           whoosh_down=whoosh(0.6, False), thump=thump(), snap=snap(), scan=scan(), data=data_chatter(),
           motor=motor(), wiper=wiper(), riser=riser(), confirm=confirm(), ping=ping(), zap=zap(), hum=hum(), motor_long=motor(11.5))

# ------------------------------------------------------------------ MUSIC (original, 96 BPM, Am F C G)
def music(d=28.0, bpm=96):
    n = int(SR * d); out = np.zeros(n); beat = 60 / bpm
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (130.8, 164.8, 196.0), (196.0, 246.9, 293.7)]
    bar = beat * 4
    for b in range(int(d / bar) + 1):
        root, third, fifth = chords[b % 4]; s0 = int(b * bar * SR)
        tt = t(bar); m = min(len(tt), n - s0)
        if m <= 0: break
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.005 * tt) for f in (root, third, fifth))
        out[s0:s0 + m] += lp(pad, 1800)[:m] * 0.08 * np.minimum(1, tt[:m] / 0.4)
        for i in range(8):  # 8th-note bass arp
            st = s0 + int(i * beat / 2 * SR); f = [root / 2, root / 2, fifth / 2, root][i % 4]
            tb = t(beat / 2); k = min(len(tb), n - st)
            if k > 0: out[st:st + k] += lp(sq(f, tb), 700)[:k] * env(len(tb), .003, .12)[:k] * 0.12
        for i in range(4):  # kick + hat
            st = s0 + int(i * beat * SR)
            if st < n:
                k = thump()[: n - st]; out[st:st + len(k)] += k * 0.18
                h = hp(rng.standard_normal(int(SR * .04)), 7000) * env(int(SR * .04), .001, .01) * 0.06
                sh = st + int(beat / 2 * SR); out[sh:sh + len(h)] += h[: max(0, n - sh)]
        # arcade melody every other bar
        if b % 2 == 1:
            for i, f in enumerate([root * 2, fifth * 2, third * 4, fifth * 2]):
                st = s0 + int(i * beat * SR); tb = t(beat * .6); k = min(len(tb), n - st)
                if k > 0: out[st:st + k] += sq(f, tb)[:k] * env(len(tb), .005, .15)[:k] * 0.035
    fade = np.minimum(1, np.minimum(np.arange(n) / SR / 1.0, (d - np.arange(n) / SR) / 1.5))
    return out * fade

# ------------------------------------------------------------------ CUE SHEET (Ep001) -> mix
FPS = 24
CUES_V001 = [  # 28 s cut: frame, sound, gain(dB), visual
    (1,   "appear",    -4, "Controller appears"),
    (44,  "click",      0, "Button A pressed"),
    (72,  "whoosh_up", -3, "Faceplate lifts"),
    (110, "thump",     -6, "Faceplate releases"),
    (150, "whoosh_down", -6, "Bottom shell drops away"),
    (152, "tick",      -4, "Components separate"),
    (160, "tick",      -4, "Components separate"),
    (168, "tick",      -4, "Components separate"),
    (176, "tick",      -4, "Components separate"),
    (240, "scan",      -6, "Push-in: scan of main chip"),
    (255, "blip",      -4, "Chip pops up"),
    (262, "data",      -6, "Chip processing"),
    (312, "snap",      -8, "Chip seats / cut to stick"),
    (336, "wiper",     -2, "Stick tilts right - X pot turns"),
    (352, "wiper",     -2, "Stick tilts left"),
    (368, "wiper",     -2, "Stick tilts up - Y pot turns"),
    (384, "wiper",     -2, "Stick tilts down"),
    (404, "whoosh_up", -8, "Cut to rumble motor"),
    (410, "motor",     -2, "Motor spins, weight wobbles"),
    (512, "click",      0, "Button A pressed again"),
    (520, "blip",      -6, "Signal pulse along trace"),
    (528, "blip",      -6, "Signal pulse"),
    (536, "data",      -8, "Pulse reaches chip"),
    (556, "ping",      -4, "Wireless ring 1"),
    (562, "ping",      -6, "Wireless ring 2"),
    (568, "ping",      -8, "Wireless ring 3"),
    (590, "riser",     -4, "Parts fly back"),
    (630, "snap",       0, "Controller reassembled"),
    (648, "confirm",   -4, "Final hero shot"),
]

CUES = [  # v002 90 s deep-dive: frame, sound, gain(dB), visual
    (1, "appear", -4, "Controller appears"), (56, "click", 0, "Button A pressed"),
    (97, "whoosh_up", -3, "Faceplate lifts"), (150, "thump", -6, "Faceplate releases"),
    (180, "whoosh_down", -6, "Bottom shell drops"),
    (217, "tick", -4, "Parts separate"), (226, "tick", -4, "Parts separate"), (235, "tick", -4, "Parts separate"), (244, "tick", -4, "Parts separate"),
    (230, "blip", -8, "Label: circuit board"), (265, "blip", -8, "Label: battery"), (290, "blip", -8, "Label: rumble motor"),
    (310, "blip", -8, "Label: main chip"), (330, "blip", -8, "Label: analogue stick"),
    (385, "whoosh_down", -6, "Button A drops back onto its dome"), (425, "snap", -6, "Cap seats on dome"),
    (450, "tick", -6, "Cap pushes dome"), (500, "click", 0, "Carbon pill touches pads"), (500, "zap", -4, "Circuit closes - pads glow"),
    (579, "tick", -4, "Release - dome springs back"),
    (638, "click", -2, "Quick tap"), (638, "zap", -8, "Glow"), (656, "click", -2, "Quick tap"), (656, "zap", -8, "Glow"),
    (673, "whoosh_up", -8, "Cut to chip"), (690, "blip", -4, "Chip pops up"), (705, "scan", -6, "Chip scans"),
    (736, "data", -9, "Scan pulses to every button"), (800, "data", -9, "Scanning"), (864, "data", -9, "Scanning"),
    (930, "snap", -8, "Chip reseats"),
    (961, "whoosh_up", -8, "Cut to stick"),
    (1025, "wiper", -2, "Tilt right - X pot turns"), (1085, "wiper", -2, "Tilt left"), (1150, "wiper", -2, "Tilt up - Y pot turns"),
    (1210, "wiper", -2, "Tilt down"), (1252, "wiper", -4, "Circle"), (1272, "wiper", -4, "Circle"),
    (1297, "whoosh_down", -8, "Cut to left motor"), (1300, "motor_long", -3, "Heavy motor spins (deep)"),
    (1420, "motor", -5, "Light motor spins (fast buzz)"),
    (1585, "whoosh_up", -8, "Cut to battery"), (1600, "hum", -8, "Power flows"),
    (1620, "blip", -12, "Power pulse"), (1640, "blip", -12, "Power pulse"), (1660, "blip", -12, "Power pulse"),
    (1729, "whoosh_down", -8, "Top-down view"), (1748, "click", 0, "Button A pressed"), (1748, "zap", -6, "Circuit closes"),
    (1772, "blip", -6, "Signal along trace"), (1786, "blip", -6, "Signal turns"), (1800, "data", -6, "Signal reaches chip"),
    (1814, "blip", -6, "Packet to radio"), (1830, "ping", -4, "Wireless ring"), (1837, "ping", -6, "Ring"), (1844, "ping", -8, "Ring"),
    (1900, "click", 0, "Real-speed press"), (1906, "blip", -6, "Fast signal"), (1931, "ping", -4, "Ring"), (1938, "ping", -6, "Ring"),
    (1990, "riser", -4, "Parts fly back"), (2090, "snap", 0, "Controller reassembled"), (2110, "confirm", -4, "Final hero shot"),
]

def mix(dur=90.0, music_db=-17):
    n = int(SR * dur); m = np.zeros((n, 2))
    mus = music(dur); m[:, 0] += mus * 10 ** (music_db / 20); m[:, 1] += mus * 10 ** (music_db / 20)
    for f, name, db, _ in CUES:
        s = LIB[name]; st = int((f - 1) / FPS * SR); k = min(len(s), n - st)
        m[st:st + k] += (s[:k] * 10 ** (db / 20))[:, None]
    peak = np.max(np.abs(m)); m = m / peak * 0.89  # ~ -1 dBFS
    return m, mus

if __name__ == "__main__":
    os.makedirs(SFX_DIR, exist_ok=True); os.makedirs(MUS_DIR, exist_ok=True)
    for k, v in LIB.items():
        wavfile.write(os.path.join(SFX_DIR, f"ito_sfx_{k}.wav"), SR, (v * 32767).astype(np.int16))
    m, mus = mix()
    wavfile.write(os.path.join(MUS_DIR, "ito_theme_01_96bpm.wav"), SR, (norm(mus, .8) * 32767).astype(np.int16))
    wavfile.write(os.path.join(HERE, "..", "RENDERS", "ito001_v002_mix.wav"), SR, (m * 32767).astype(np.int16))
    with open(os.path.join(HERE, "..", "RENDERS", "ito001_v002_cuesheet.csv"), "w") as fh:
        fh.write("time,frame,visual,sound,gain_db\n")
        for f, name, db, vis in CUES:
            fh.write(f"{(f-1)/FPS:05.2f},{f},{vis},{name},{db}\n")
    print("audio done")
