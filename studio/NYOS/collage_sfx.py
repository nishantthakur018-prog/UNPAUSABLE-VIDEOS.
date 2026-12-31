"""Code sound effects for collage.py: paper slap when a piece lands, thud for stamps, soft tick for string pins.  collage_sfx.py out.wav"""
import sys, wave, numpy as np
SR = 48000; a = np.zeros(SR * 10); r = np.random.default_rng(3)
def add(t, s): i = int(t * SR); n = min(len(s), len(a) - i); a[i:i + n] += s[:n]
def noise(d, decay, smooth): x = r.standard_normal(int(d * SR)); x = np.convolve(x, np.ones(smooth) / smooth, 'same'); return x * np.exp(-np.arange(len(x)) / SR * decay)
def thud(): t = np.arange(int(.35 * SR)) / SR; return .5 * np.sin(2 * np.pi * (75 * t - 40 * t * t)) * np.exp(-t * 14) + .25 * np.pad(noise(.08, 50, 12), (0, len(t) - int(.08 * SR)))
for t in (.25, .9, 2.4, 3.8, 5.6, 6.9): add(t + .12, .22 * noise(.14, 28, 4))
for t in (1.9, 3.3, 4.9, 8.3): add(t + .14, .75 * thud())
for t in (2.6, 4.1, 5.9, 7.2): add(t + .55, .12 * noise(.03, 140, 3))
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
