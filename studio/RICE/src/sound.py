"""Original effects, made from noise and sine waves, placed on the same frames as the picture. python sound.py OUT.wav"""
import sys, wave, numpy as np
R = 48000; N = 8 * R; mix = np.zeros((N, 2)); rng = np.random.default_rng(11)
LAND = {1: 20, 2: 34, 3: 44, 4: 53, 5: 61, 6: 68, 7: 75, 8: 82, 9: 89, 10: 96, 11: 103, 12: 110, 13: 117, 14: 124}


def put(sec, x, gain, pan=0.0):
    i = int(sec * R)
    if i < 0: x, i = x[-i:], 0
    x = x[:N - i]
    mix[i:i + len(x), 0] += x * gain * np.sqrt((1 - pan) / 2); mix[i:i + len(x), 1] += x * gain * np.sqrt((1 + pan) / 2)


t = lambda d: np.arange(int(d * R)) / R


def band(d, lo, hi):
    n = int(d * R); sp = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / R)
    sp *= np.clip((f - lo * .7) / (lo * .3 + 1), 0, 1) * np.clip((hi * 1.3 - f) / (hi * .3), 0, 1)
    x = np.fft.irfft(sp, n); return x / np.abs(x).max()


def tick(): 
    x = t(.07); return (band(.07, 1800, 9000) * .8 + .5 * np.sin(2 * np.pi * rng.uniform(2600, 3900) * x)) * np.exp(-x * 95)


def swell(d, lo, hi, peak=.5):
    u = t(d) / d; return band(d, lo, hi)[:len(u)] * np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5)


def thud(d, f0):
    x = t(d); return np.sin(2 * np.pi * (f0 * x - f0 * .22 * x * x / d)) * np.exp(-x * 4.2) * np.minimum(1, x * 400)


put(0.0, swell(.72, 300, 2600, .9), .22)                      # the falling grain
put(20 / 30, tick(), .95); put(20 / 30, thud(.18, 140), .25)  # contact
put(26 / 30, tick(), .3, .1)                                  # end of the bounce
for n, f in LAND.items():
    if n == 1: continue
    count = min(2 ** (n - 1), 420); span = min(11, 1 + n * .8) / 30
    for i in range(count):
        put(f / 30 + rng.random() * span + (0 if n < 5 else -2 / 30), tick(), (.55 if n < 4 else .9 / count ** .42) * rng.uniform(.5, 1), rng.uniform(-.6, .6))
    if n >= 8: put(f / 30 - .05, swell(.5, 500, 6000, .25), .06 + .022 * (n - 8))
for s, g, p in ((.9, .16, -.4), (1.55, .15, .4), (2.4, .18, -.3), (3.2, .2, .3)):
    put(s, swell(.45, 250, 1800), g, p)                        # camera passes
put(4.25, swell(.85, 200, 5000, .88), .5)                      # dive into the rice
put(150 / 30, thud(1.5, 66), .85)                              # out into the truck
put(5.0, swell(2.9, 900, 8000, .35), .26)                      # rice pouring
put(5.2, swell(2.75, 30, 150, .4), .3)                         # low rumble
put(6.4, thud(1.1, 52), .7)                                    # "one full truck"
put(7.45, swell(.55, 300, 2600, .85), .26)                     # the next grain
mix *= .89 / np.abs(mix).max()
mix[-400:] *= np.linspace(1, 0, 400)[:, None]
with wave.open(sys.argv[1], 'wb') as w:
    w.setparams((2, 2, R, 0, 'NONE', 'NONE')); w.writeframes((mix * 32767).astype('<i2').tobytes())
