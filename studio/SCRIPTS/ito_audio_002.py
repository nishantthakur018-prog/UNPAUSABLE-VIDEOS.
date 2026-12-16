"""ITO002 keyboard - sound mix (30 fps cue sheet). Reuses the shared library in ito_audio.py."""
import os, numpy as np
from scipy.io import wavfile
import ito_audio as A

FPS, DUR = 30, 75.0
def thock():   # deep keyboard "thock" (key bottoming out)
    tt = A.t(0.12); f = 260 * np.exp(-tt * 30) + 140
    x = np.sin(2 * np.pi * np.cumsum(f) / A.SR) * A.env(len(tt), 0.001, 0.03)
    x[: int(0.01 * A.SR)] += A.bp(A.rng.standard_normal(int(0.01 * A.SR)), 1500, 5000) * 0.6
    return A.norm(x, 0.8)
def sharp_click():  # click-jacket snap
    n = int(A.SR * 0.04); return A.norm(A.hp(A.rng.standard_normal(n), 3500) * A.env(n, 0.0003, 0.004), 0.9)
def bump():
    n = int(A.SR * 0.05); return A.norm(A.bp(A.rng.standard_normal(n), 600, 2000) * A.env(n, 0.001, 0.01), 0.5)
LIB = dict(A.LIB, thock=thock(), sharp=sharp_click(), bump=bump())

CUES = [  # frame (30 fps), sound, dB, visual
    (1, "appear", -4, "Keyboard appears"), (66, "thock", 0, "Key pressed"), (66, "sharp", -6, "Click"),
    (130, "whoosh_up", -3, "Keycaps lift off"), (150, "tick", -6, "Caps pop"), (165, "tick", -6, "Caps pop"), (180, "tick", -6, "Caps pop"),
    (230, "whoosh_up", -8, "Frame lifts"), (300, "whoosh_down", -6, "Camera to big switch"), (345, "snap", -6, "Big switch appears"),
    (350, "whoosh_up", -6, "Switch explodes"), (360, "blip", -10, "Label keycap"), (375, "blip", -10, "Label stem"),
    (390, "blip", -10, "Label spring"), (405, "blip", -10, "Label housing"), (420, "blip", -10, "Label leaves"),
    (440, "whoosh_down", -8, "Switch closes"), (475, "snap", -4, "Switch locks"),
    (520, "riser", -10, "Slow press starts"), (592, "zap", -4, "Leaves touch at 2 mm - circuit closed"), (640, "thock", -2, "Bottom out 4 mm"),
    (810, "tick", -6, "Release"), (848, "thock", -2, "Quick tap"), (873, "thock", -2, "Quick tap"),
    (905, "whoosh_up", -8, "Cut to 3 switch types"),
    (978, "thock", -2, "Linear: smooth"), (1053, "bump", 0, "Tactile: bump"), (1071, "thock", -4, "Tactile bottom"),
    (1128, "sharp", 0, "Clicky: jacket snaps"), (1146, "thock", -4, "Clicky bottom"),
    (1198, "thock", -4, "All three"), (1206, "bump", -4, "All three"), (1214, "sharp", -2, "All three"),
    (1262, "whoosh_down", -8, "Top-down board"), (1300, "scan", -8, "Chip starts scanning"), (1336, "data", -12, "Scanning"),
    (1420, "zap", -4, "Key pressed - row lights"), (1440, "blip", -8, "Found it"), (1545, "blip", -8, "Diode"),
    (1651, "whoosh_up", -8, "Signal chapter"), (1690, "thock", 0, "Key pressed"), (1702, "blip", -6, "Pulse"), (1726, "blip", -6, "Pulse"),
    (1738, "data", -8, "Chip packs key code"), (1762, "blip", -6, "To USB"), (1786, "blip", -6, "Cable"), (1774, "hum", -14, "Cable"),
    (1774, "appear", -8, "Screen on"), (1774, "confirm", -6, "Letter A appears"),
    (1880, "thock", -2, "Real-speed press"), (1909, "confirm", -10, "Letter again"),
    (1975, "riser", -4, "Keycaps rain back"), (2050, "snap", 0, "Keyboard rebuilt"), (2146, "thock", 0, "Final press"), (2160, "confirm", -4, "End card"),
]

def mix(music_db=-17):
    n = int(A.SR * DUR); m = np.zeros((n, 2))
    mus = A.music(DUR); m += (mus * 10 ** (music_db / 20))[:, None]
    for f, name, db, _ in CUES:
        s = LIB[name]; st = int((f - 1) / FPS * A.SR); k = min(len(s), n - st)
        if k > 0: m[st:st + k] += (s[:k] * 10 ** (db / 20))[:, None]
    return m / np.max(np.abs(m)) * 0.79

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    wavfile.write(os.path.join(root, "RENDERS/ito002_mix.wav"), A.SR, (mix() * 32767).astype(np.int16))
    for k in ("thock", "sharp", "bump"):
        wavfile.write(os.path.join(root, f"SOUND_EFFECTS/ito_sfx_{k}.wav"), A.SR, (LIB[k] * 32767).astype(np.int16))
    with open(os.path.join(root, "ITO002_sound_cue_sheet.csv"), "w") as fh:
        fh.write("time,frame,visual,sound,gain_db\n")
        for f, name, db, vis in CUES: fh.write(f"{(f-1)/FPS:05.2f},{f},{vis},{name},{db}\n")
    print("ITO002 audio done")
