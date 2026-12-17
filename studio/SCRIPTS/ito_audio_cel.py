"""S01 gaming mouse, cel-shaded cut: same beat-synced score + SFX as the S01 mix, with click/step events taken from the Three.js timeline."""
import os, numpy as np
from scipy.io import wavfile
import ito_audio_s01 as S
SR = S.SR
fin = []
for i, rate in enumerate((2, 4, 8, 16)):
    for k in range(int(rate * 2.5)):
        fin.append(round(1265 + 75 * i + k * 30 / rate))
ST = []
f = 975
while f < 1100: ST.append(f); f += 20
while f < 1180: ST.append(f); f += 10
while f < 1255: ST.append(f); f += 5
m = S.mix({"clicks": fin, "steps": ST})
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
wavfile.write(os.path.join(root, "RENDERS/cel_mix.wav"), SR, (np.stack([m, m], 1) * 32767).astype(np.int16))
print("cel audio done", len(fin), "clicks", len(ST), "steps", len(m) / SR, "s")
