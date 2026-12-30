"""All sound made here with numpy (no downloads). sound.py : reads audio/voice.wav + times.json, writes audio/stems/*.wav, audio/mix.wav and CUE_SHEET.md
Journey: sneaky-funny bass -> dark breath -> nervous pulse -> silence -> deep blood pulse -> wide drama -> nothing but the voice -> warm chords"""
import os, json, numpy as np, soundfile as sf, pyloudnorm as pl; from scipy.signal import butter, sosfiltfilt, fftconvolve, resample_poly; from scipy.ndimage import minimum_filter1d, uniform_filter1d
A = os.path.dirname(os.path.abspath(__file__)) + '/../audio'; J = json.load(open(A + '/times.json')); L, W, WD = J['line'], J['word'], J['words']; wt = lambda w, l: [x[1] for x in WD if x[0].lower() == w and x[3] == l][0]
SR = 48000; DUR = round(J['end'] * 30) / 30; N = int(SR * DUR); t = np.arange(N) / SR; R = np.random.default_rng(7); CUE = []
bp = lambda x, a, b, o=2: sosfiltfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x); lp = lambda x, a, o=2: sosfiltfilt(butter(o, a, 'low', fs=SR, output='sos'), x); hp = lambda x, a, o=2: sosfiltfilt(butter(o, a, 'high', fs=SR, output='sos'), x)
nz = lambda n=N: R.normal(0, 1, n); env = lambda *p: np.interp(t, [a for a, _ in p], [b for _, b in p]); norm = lambda x: x / (np.abs(x).max() + 1e-9); tt = lambda d: np.arange(int(d * SR)) / SR; swp = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
irn = int(2.6 * SR); ir = np.stack([lp(R.normal(0, 1, irn), 4500) * np.exp(-np.arange(irn) / SR / .6) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def st(x, w=.3): y = np.roll(x, int(.011 * SR)); return np.stack([x + w * y, x - w * y], 1)
def put(tr, at, x, g=1., pan=0.):
    i = int(max(at, 0) * SR); x = x[:max(0, N - i)]; tr[i:i + len(x)] += np.stack([x * np.sqrt(.5 - pan / 2), x * np.sqrt(.5 + pan / 2)], 1) * g * 1.41
def cue(at, what, why): CUE.append((at, what, why))
def fx_(at, x, g, what, why, pan=0.): put(fx, at, x, g, pan); cue(at, what, why)
# ---- little instruments
def hit(f0=95, f1=36, d=2.2): q = tt(d); x = swp(f1 + (f0 - f1) * np.exp(-q * 9)) * np.exp(-q * 2.1); x += lp(nz(len(q)), 900) * np.exp(-q * 16) * 1.4; return norm(np.tanh(1.5 * x) * np.clip(q / .002, 0, 1) * np.clip((d - q) / .2, 0, 1))
def whoosh(d, a=300, b=2500, pk=.6): q = tt(d); return norm(bp(nz(len(q)), a, b) * np.where(q < pk * d, (q / (pk * d)) ** 2, np.clip((d - q) / ((1 - pk) * d), 0, 1) ** 2))
def bass(f, d=.42): q = tt(d); return norm(sum(np.sin(2 * np.pi * f * h * q) / h ** 1.5 for h in (1, 2, 3, 4)) * np.exp(-q * 7) * np.clip(q / .004, 0, 1) + .12 * bp(nz(len(q)), 700, 1800) * np.exp(-q * 60))
def pizz(f): q = tt(.5); return norm(sum(np.sin(2 * np.pi * f * h * q) * np.exp(-q * (9 + 5 * h)) / h for h in range(1, 7)) * np.clip(q / .002, 0, 1))
def pop(f=520): q = tt(.12); return norm(swp(f * (.55 + .9 * np.exp(-q * 45))) * np.exp(-q * 38) * np.clip(q / .002, 0, 1))
def tick(f=2100): q = tt(.08); return norm(np.sin(2 * np.pi * f * q) * np.exp(-q * 80) + hp(nz(len(q)), 3500) * np.exp(-q * 300) * .4)
def thump(f=54, d=.34): q = tt(d); return norm(swp(f + 38 * np.exp(-q * 45)) * np.exp(-q * 12) + .10 * lp(nz(len(q)), 500) * np.exp(-q * 50))
def bell(f, d=2.2): q = tt(d); return norm(sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * k) for r, g, k in ((1, 1, 2.2), (2.01, .35, 3.6), (3.02, .15, 6), (5.4, .06, 11))) * np.clip(q / .003, 0, 1))
def pad(fs, d, a=1.0, b=1.0, dark=1.7, m=6):
    q = tt(d); o = np.zeros((len(q), 2)); ev = np.clip(q / a, 0, 1) ** 1.4 * np.clip((d - q) / b, 0, 1)
    for j, f in enumerate(fs):
        for s in (-1, 1): x = sum(np.sin(2 * np.pi * f * (1 + s * .002) * h * q + R.random() * 6.28) / h ** dark for h in range(1, m + 1)) * ev * (1 + .10 * np.sin(2 * np.pi * (.15 + .06 * j) * q + j)); o += np.stack([x * (.5 - .3 * s), x * (.5 + .3 * s)], 1) * (1. if j == 0 else .5)
    return o / 3
def add(tr, at, x, g): i = int(at * SR); x = x[:N - i]; tr[i:i + len(x)] += x * g
# ---- voice
a, r = sf.read(A + '/voice.wav'); vo = np.zeros(N); a = resample_poly(a, SR, r); vo[:len(a)] = a; vo = hp(vo, 70); vo = vo + .20 * bp(vo, 95, 200) + .20 * hp(vo, 3200); e = np.sqrt(lp(vo ** 2, 12).clip(1e-9)); vo *= (np.maximum(e, .03) / .03) ** -.28; vo = np.stack([vo, vo], 1); vo = vo + (rev(vo, 1) - vo) * .035
mu, fx, pl_ = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)); PL = L[2][0] - .35; C = [W['what'] - .16, L[3][0] - .15, L[4][0] - .20, W['causing'] - .06, W['and_racing'] - .06, L[5][0] - .30, L[7][0] - .22, L[8][0] - .15, L[9][0] - .20, L[10][0] - .22]; his, only, some = W['his'], W['only'], L[6][0]
# ---- 1 mischief: tiptoe bass + plucks, stops dead when the body answers
BT = .30; k = 0; x = .0; BS = [55, 0, 65.4, 0, 73.4, 77.8, 73.4, 65.4]
while x < his - .30:
    f = BS[k % 8]
    if f: put(mu, x, bass(f), .34)
    if k % 2: put(mu, x, tick(3400), .035, .3)
    if k % 4 == 2: put(mu, x, pizz(440 * 2 ** ((0, 3, 1, 6)[(k // 4) % 4] / 12)), .10, -.3); put(mu, x + .02, pizz(523.3 * 2 ** ((0, 3, 1, 6)[(k // 4) % 4] / 12)), .06, .3)
    x += BT; k += 1
cue(0, 'music: tiptoe bass, plucked strings', 'he is confident, we already smile'); cue(his - .3, 'music stops for a beat', 'the body answers')
# ---- 2 mystery + dark
add(mu, his - .05, pad((36.7, 73.4, 110, 155.6), C[1] - his + .8, .25, .9), .20); add(mu, C[1] - .5, pad((36.7, 77.8, 116.5, 146.8), C[2] - C[1] + 1., .9, .7), .24); cue(his, 'music: low mystery chord (D minor)', 'inside view'); cue(C[1], 'music: darker chord, slow heart pulse', 'smoke goes in')
def lub(at, g=.5): put(mu, at, thump(52), g); put(mu, at + .20, thump(44), g * .7)
x = his + .1
while x < C[2] - .35: lub(x, .34); x += .86
# ---- 3 nervous pulse gets faster until it cuts to silence
x = C[2]; k = 0
while x < C[5] - .02:
    u = (x - C[2]) / (C[5] - C[2]); put(mu, x, bass((73.4, 73.4, 77.8, 73.4, 87.3, 77.8)[k % 6], .22), .20 + .12 * u); put(mu, x, tick(2600 + 900 * (k % 2)), .05 + .05 * u, .5 * (-1) ** k); x += .25 - .07 * u; k += 1
add(mu, C[2] - .3, pad((36.7, 77.8, 110, 164.8, 233.1), C[5] - C[2] + .25, 1.2, .04, 1.4), .20); cue(C[2], 'music: nervous pulse, speeds up', 'too many nerve signals'); cue(C[5], 'music cut', 'pattern break before the second danger')
# ---- 4 the drop, then deep blood pulse
q = tt(some - only + .3); add(mu, only, pad((29.1, 58.3), some - only + .5, 1.2, .3), .16); x = some - .05
while x < C[7] - .4: lub(x, .50); x += .92 if x < C[6] else .80
add(mu, some - .1, pad((29.1, 58.3, 87.3, 138.6), C[6] - some + .8, .8, .8), .25); add(mu, C[6] - .3, pad((32.7, 65.4, 98, 155.6, 196), C[7] - C[6] + .8, .8, .7), .25); cue(only, 'one very low tone only', 'the unknown molecule comes'); cue(some, 'music: deep, wide pulse', 'blood and oxygen')
# ---- 5 drama builds, 6 stripped, 7 warm ending
add(mu, C[7] - .2, pad((36.7, 73.4, 110, 174.6), W['including'] - C[7] + .4, .8, .3), .22); add(mu, W['including'] - .1, pad((34.6, 69.3, 103.8, 164.8, 207.7), C[8] - W['including'] + .1, .4, .5, 1.45), .30); x = wt('tobacco', 8); k = 0
while x < C[8] - .3: put(mu, x, thump(58, .3), .22 + .05 * (k % 4 == 0)); x += .42; k += 1
cue(C[7], 'music: dramatic build', 'thousands of chemicals'); cue(C[8], 'music almost gone', 'the message needs quiet')
add(mu, W['your_body'] - .1, pad((55, 110, 164.8), C[9] - W['your_body'] + .7, .8, .8), .10); e_ = DUR
for s0, s1, fs in ((C[9] - .1, W['if_you'], (43.65, 130.8, 174.6, 220)), (W['if_you'] - .4, W['send'], (49, 123.5, 196, 246.9)), (W['send'] - .4, e_ - .55, (65.4, 130.8, 196, 329.6))): add(mu, s0, pad(fs, s1 - s0 + .5, .7, .6), .19)
for i, (x, f) in enumerate(((C[9] + .1, 523.3), (W['if_you'], 587.3), (W['if_you'] + 1.6, 659.3), (W['send'], 784), (W['send'] + .7, 1046.5))): put(mu, x, bell(f), .055, (-.4, .4)[i % 2])
for x, f in ((e_ - .90, 55), (e_ - .60, 65.4), (e_ - .30, 73.4)): put(mu, x, bass(f), .30)
cue(C[9], 'music: warm major chords, soft bells', 'hope: quitting helps'); cue(e_ - .9, 'three tiptoe bass notes', 'leads back into the first second (loop)'); mu = rev(mu, .30)
# ---- places
rm = env((0, 1), (his, .8), (his + .4, 0), (C[3] - .01, 0), (C[3], .8), (C[4], 0), (C[8] - .05, 0), (C[8], 1), (DUR, 1)); pl_ += st(norm(lp(nz(), 260)) * .35 * rm, .4); wet = env((0, 0), (his, 0), (his + .4, .8), (C[3] - .01, .8), (C[3], 0), (C[4], .8), (C[5], .5), (C[7], .9), (C[7] + .2, 0), (DUR, 0)); pl_ += st(norm(lp(nz(), 110)) * .55 * wet * (1 + .35 * np.sin(2 * np.pi * .34 * t)), .5); cue(0, 'quiet room tone', 'his room'); cue(his, 'soft inner-body rumble', 'inside view')
# ---- hits: every one belongs to something you can see
q = tt(.8); fx_(0, norm(bp(nz(len(q)), 250, 1200) * np.exp(-q * 9) + 1.2 * swp(70 + 60 * np.exp(-q * 20)) * np.exp(-q * 12)), .42, 'soft thud + paper rattle', 'the cigarette bundle and packs stand on the desk'); fx_(.1, whoosh(2.0, 180, 1100, .5), .10, 'slow air', 'camera pulls back'); fx_(1.35, pop(700), .16, 'pop', 'warning sign appears'); put(fx, 1.43, bell(1318, .5), .05)
fx_(his, hit(80, 34, 2.0), .75, 'deep body hit', 'his chest lights up'); q = tt(.7); fx_(his + .05, norm(swp(np.linspace(180, 700, len(q))) * np.sin(np.pi * q / .7) ** 2 + .4 * bp(nz(len(q)), 800, 4000) * np.sin(np.pi * q / .7) ** 3), .14, 'rising shimmer', 'the glass window opens on his chest'); fx_(C[0] - .55, whoosh(.9, 200, 1600, .62), .34, 'whoosh', 'we dive into his chest'); q = tt(.34); fx_(W['sitting'] + .38, norm(swp(np.where(q < .16, 150 + 500 * q, 330 - 900 * (q - .16))) * np.sin(np.pi * q / .34) ** 1.5 + .3 * lp(nz(len(q)), 500) * np.sin(np.pi * q / .34)), .26, 'gulp', 'he swallows'); fx_(PL - .02, hit(90, 40, 1.0), .26, 'low knock', 'the pile, very close'); fx_(C[0] + .02, hit(70, 32, 1.8), .40, 'low bloom', 'whole glass body')
for i, x in enumerate((.6, .85, 1.1)): fx_(C[0] + x, tick(1700 + 200 * i), .14, 'tick', ('WINDPIPE', 'LUNGS', 'HEART')[i] + ' label', (.1, -.4, .4)[i])
q = tt(2.6); fx_(C[1] - .05, norm(bp(nz(len(q)), 300, 1500) * np.clip(q / 1.2, 0, 1) ** 1.3 * np.clip((2.6 - q) / .9, 0, 1) + .5 * lp(nz(len(q)), 250) * np.sin(np.pi * q / 2.6)), .34, 'slow breath in', 'smoke is pulled down the windpipe'); fx_(wt('toxic', 3) - .1, hit(65, 30, 1.8), .42, 'low hit', 'TOXIC SMOKE')
E1 = W['and_lungs']; [put(fx, E1 + .05 + d, pop(f), .26, p) for d, f, p in ((0, 430, -.4), (.05, 520, -.3), (.10, 470, .3), (.15, 560, .4))]; cue(E1 + .05, 'four soft pops', 'the lungs open their eyes'); q = tt(.9); fx_(wt('impressed', 3) - .1, norm(sum(np.sin(2 * np.pi * np.cumsum(f * (1 - .10 * np.clip(q / .8, 0, 1) ** 2)) / SR) * h for f, h in ((155.6, 1), (311, .5), (466, .3))) * np.clip(q / .04, 0, 1) * np.clip((.9 - q) / .35, 0, 1)), .13, 'short unimpressed "mwomp" (muted)', 'half closed eyes look at us')
q = tt(1.1); fx_(C[2] - .05, norm(hp(np.sign(np.sin(2 * np.pi * 61 * q)) * (nz(len(q)) * .5 + 1), 900) * np.exp(-q * 3.2)), .13, 'electric crackle', 'nerves light up')
for i in range(26): x = C[2] + .3 + (C[3] - C[2] - .4) * (i / 26) ** .8; put(fx, x, tick(R.uniform(2500, 5200)), .05 + .06 * i / 26, R.uniform(-.8, .8))
cue(C[2] + .3, 'sparks, more and more', 'signals run along the nerves'); q = tt(.75); fx_(wt('nausea', 4) - .02, norm(np.sin(2 * np.pi * np.cumsum(62 + 26 * np.sin(2 * np.pi * 5.2 * q)) / SR) * np.sin(np.pi * q / .75) + .25 * bp(nz(len(q)), 150, 500) * np.sin(np.pi * q / .75) * (.5 + .5 * np.sin(2 * np.pi * 9 * q))), .36, 'stomach gurgle', 'NAUSEA, his cheeks puff'); q = tt(1.0); fx_(W['dizzi'] - .05, norm(np.sin(2 * np.pi * np.cumsum(420 + 130 * np.sin(2 * np.pi * 2.4 * q)) / SR) * np.sin(np.pi * q / 1.0) ** 2), .07, 'wobbling whistle', 'DIZZINESS, the room tilts')
x = W['and_racing'] - .06
while x < C[5] - .15: put(fx, x, thump(60, .2), .62); put(fx, x + .11, thump(50, .2), .42); x += .40
cue(W['and_racing'], 'fast close heartbeat', 'heart close-up, 150 per minute'); fx_(C[5] - .34, whoosh(.36, 250, 2200, .9), .30, 'suck-in, then silence', 'dive into the heart'); q = tt(1.4); fx_(C[5], norm(lp(nz(len(q)), 300) * np.exp(-q * 2.4)), .18, 'one muffled splash', 'we are in the blood'); fx_(only - .10, hit(50, 27, 3.2), .80, 'sub drop', 'the unknown molecule floats in'); q = tt(1.6); fx_(only + .1, norm(sum(np.sin(2 * np.pi * f * q) for f in (311, 329.6)) * np.sin(np.pi * q / 1.6) ** 2), .045, 'thin uneasy tone', '"?" label')
for i in range(9): put(fx, some + .3 + i * .55 + R.uniform(-.1, .1), whoosh(.7, 90, 420, .5), .13, R.uniform(-.8, .8))
cue(some + .3, 'soft low passes', 'red blood cells drift past the camera'); fx_(C[6] - .34, whoosh(.42, 200, 1800, .8), .26, 'whoosh', 'dive into a red blood cell'); put(fx, C[6], hit(75, 34, 1.6), .35); b = W['bind']
for i, d in enumerate((-.45, .10, .75)): x = b + d; q = tt(.22); fx_(x, norm(swp(150 + 260 * np.exp(-q * 60)) * np.exp(-q * 20) + hp(nz(len(q)), 1800) * np.exp(-q * 130) * .7), .50, 'clamp', 'carbon monoxide locks into seat %d' % (i + 1), (.4, -.4, .4)[i]); q = tt(.35); put(fx, x + .03, norm(swp(np.linspace(900, 500, len(q))) * np.exp(-q * 12)), .10, (.6, -.6, .6)[i])
for j in range(5): put(fx, W['harder'] - .3 + .32 * j, pop(300), .20, (-1) ** j * .5)
cue(W['harder'] - .3, 'five soft bumps', 'oxygen finds no free seat'); fx_(C[7] - .05, whoosh(1.5, 300, 3200, .35), .24, 'grainy burst', 'cloud of chemicals')
for i in range(46): put(fx, C[7] + R.uniform(.1, W['including'] - C[7] - .2), tick(R.uniform(900, 3800)), R.uniform(.03, .08), R.uniform(-.9, .9))
cue(C[7] + .1, 'many tiny knocks', 'molecules fill the screen'); q = tt(1.0); fx_(W['including'] - 1.0, norm(bp(nz(len(q)), 400, 3000) * q ** 2.5), .20, 'rise, cut', 'before the reveal'); fx_(W['including'], hit(85, 31, 2.6), .85, 'biggest hit', 'healthy and damaged lungs'); put(fx, W['including'] + .35, hit(60, 28, 2.2), .45)
r_ = W['remind']; q = tt(1.1); fx_(r_ - .05, norm(bp(nz(len(q)), 180, 900) * np.sin(np.pi * q / 1.1) ** .7 * (1 + .3 * np.sin(2 * np.pi * 23 * q))), .30, 'sliding over wood', 'he pushes the pile away'); y = W['your_body']; fx_(y - .06, bell(587.3, 1.6), .13, 'single bell', 'warning sign, YOUR BODY IS NOT A TEST LAB'); put(fx, y - .06, hit(70, 36, 1.4), .32)
q = tt(.55); g = [(C[8] + .25, 233.1), (C[8] + .55, 220)]; [put(fx, a_, norm(sum(np.sin(2 * np.pi * f * h * tt(.32)) / h ** 1.2 for h in range(1, 6)) * np.clip(tt(.32) / .03, 0, 1) * np.clip((.32 - tt(.32)) / .12, 0, 1)), .07) for a_, f in g]; cue(C[8] + .25, 'tiny two-note fail sound', 'he looks at the pile again, not so proud now'); fx_(W['if_you'], pop(620), .15, 'pop', 'GET HELP TO QUIT'); fx_(W['send'], pop(760), .20, 'pop', 'he waves, phone lights up'); put(fx, W['send'] + .15, bell(1174.7, .9), .08, .4); fx_(e_ - .5, whoosh(.5, 250, 1500, .8), .12, 'air', 'camera swings back to the first picture'); fx = rev(fx, .18)
# ---- mix
M = pl.Meter(SR); lev = lambda x, l: x * 10 ** ((l - M.integrated_loudness(x)) / 20); vo = lev(vo, -15.5); mu = lev(mu, -25.5); pl_ = lev(pl_, -34); fx = fx * .42; key = np.sqrt(lp(vo.mean(1) ** 2, 3).clip(0)); dk = 1 - .42 * np.clip(key / .05, 0, 1); mu *= dk[:, None]; fx *= (.45 + .55 * dk)[:, None]
fd = np.clip((DUR - t) / .03, 0, 1)[:, None]; mix = lev((vo + mu + pl_ + fx) * fd, -14.2); pk = 10 ** (-1.5 / 20); ab = np.abs(mix).max(1); G = uniform_filter1d(minimum_filter1d(np.minimum(1, pk / np.maximum(ab, 1e-6)), int(.012 * SR)), int(.010 * SR)); mix = np.clip(mix * G[:, None], -pk, pk); os.makedirs(A + '/stems', exist_ok=True)
for n, x in dict(voice=vo, music=mu, places=pl_, hits=fx).items(): sf.write(f'{A}/stems/{n}.flac', x * .8, SR, subtype='PCM_16')
sf.write(A + '/mix.wav', mix, SR, subtype='PCM_24'); tp = 20 * np.log10(np.abs(resample_poly(mix, 4, 1)).max()); print('loudness %.1f LUFS, true peak %.2f dB, %.2f s' % (M.integrated_loudness(mix), tp, DUR)); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
for a_ in np.arange(0, DUR - 1, 2.0): s = slice(int(a_ * SR), int((a_ + 2) * SR)); print('%4.0f voice %4.0f music %4.0f hits %4.0f' % (a_, db(vo[s]), db(mu[s]), db(fx[s])))
open(A + '/../CUE_SHEET.md', 'w').write('# Sound cue sheet\nAll sounds are made in `src/sound.py`. No downloads, no samples, free to use.\n\n| Time | Sound | What you see |\n|---|---|---|\n' + '\n'.join('| %05.2f | %s | %s |' % c for c in sorted(CUE, key=lambda c: c[0])) + '\n')
