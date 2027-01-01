"""Original effects from noise and sine waves, on the picture's frames. python sound.py OUT.wav"""
import sys, wave, numpy as np
R = 48000; N = 8 * R; mix = np.zeros((N, 2)); rng = np.random.default_rng(3)
t = lambda d: np.arange(int(d * R)) / R


def put(sec, x, gain, pan=0.0):
    i = int(sec * R); x = x[:N - i]
    mix[i:i + len(x), 0] += x * gain * np.sqrt((1 - pan) / 2); mix[i:i + len(x), 1] += x * gain * np.sqrt((1 + pan) / 2)


def band(d, lo, hi):
    n = int(d * R); sp = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / R)
    sp *= np.clip((f - lo * .7) / (lo * .3 + 1), 0, 1) * np.clip((hi * 1.3 - f) / (hi * .3), 0, 1)
    x = np.fft.irfft(sp, n); return x / np.abs(x).max()


def swell(d, lo, hi, peak=.5):
    u = t(d) / d; return band(d, lo, hi)[:len(u)] * np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5)


def click(f0):
    x = t(.14); return (np.sin(2 * np.pi * f0 * x) + .6 * band(.14, 1500, 8000)[:len(x)]) * np.exp(-x * 45)


def thud(d, f0):
    x = t(d); return np.sin(2 * np.pi * (f0 * x - f0 * .22 * x * x / d)) * np.exp(-x * 4) * np.minimum(1, x * 400)


# jet cabin: low roar all the way through (same level at both ends, so the loop has no seam)
put(0, band(8, 35, 260), .16); put(0, band(8, 300, 1400), .035)
x = t(1.3); put(0, np.sin(2 * np.pi * 2300 * x + 2 * np.sin(2 * np.pi * 7 * x)) * np.sin(np.pi * x / 1.3) ** 2, .05)  # thin whistle at the hole
put(0, swell(.5, 700, 5000, .2), .18)
put(1.1, swell(1.15, 150, 3500, .75), .5)                      # pull back
for fr, f0, pan in ((94, 900, -.3), (106, 1180, 0), (118, 700, .3)):
    put(fr / 30, click(f0), .55, pan)
put(2.5, swell(.9, 200, 2000, .5), .24)                        # panes slide out
put(136 / 30, swell(2.0, 2500, 9500, .35), .24)                # air through the hole
put(166 / 30, thud(1.4, 58), .9)                               # the load on the outer pane
put(6.3, swell(.8, 250, 2500, .6), .24)                        # panes go home
put(214 / 30, click(1500), .35)
for i, f0 in enumerate((2100, 2700, 3400)):                    # frost shimmer
    x = t(.5); put(6.75 + i * .09, np.sin(2 * np.pi * f0 * x) * np.exp(-x * 9), .07)
put(7.25, swell(.75, 300, 4000, .9), .36)                      # dive back into the hole
mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[1], 'wb') as w:
    w.setparams((2, 2, R, 0, 'NONE', 'NONE')); w.writeframes((mix * 32767).astype('<i2').tobytes())
