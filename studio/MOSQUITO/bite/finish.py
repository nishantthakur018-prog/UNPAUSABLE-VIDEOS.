"""Captions + sound.  finish.py <frames dir> <voice.wav> <out.mp4>"""
import sys, os, subprocess, tempfile, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
FR, VO, OUT = sys.argv[1:4]; TMP = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(FR)))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 70)
v, sr = sf.read(VO, dtype='float32'); v = v if v.ndim == 1 else v.mean(1)
loud = np.where(np.abs(v) > .02)[0]; v = v[max(0, loud[0] - 200):loud[-1] + 2000]
tempo = max(1., len(v) / sr / 2.85)
sf.write(TMP + '/v.wav', v, sr); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', TMP + '/v.wav', '-af', 'atempo=%.3f' % tempo, '-ar', '48000', TMP + '/vf.wav'], check=True)
v, sr = sf.read(TMP + '/vf.wav', dtype='float32')
WORDS = 'What really happens when a mosquito bites you?'.split()
# word starts: share the speaking time by letters
w = np.array([len(x) + 2 for x in WORDS], float); at = np.r_[0, np.cumsum(w)[:-1]] / w.sum() * (len(v) / sr)
GROUPS = [(0, 3), (3, 6), (6, 9)]; KEY = {'mosquito', 'happens', 'you?'}
for n in range(90):
    t = n / 30; im = Image.open('%s/%05d.png' % (FR, n)).convert('RGB').resize((1080, 1920), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA')
    now = max(i for i in range(len(WORDS)) if at[i] <= t); a, b = [g for g in GROUPS if g[0] <= now < g[1]][0]
    shown = WORDS[a:now + 1]; full = ' '.join(WORDS[a:b]); x = 540 - d.textlength(full, F) / 2
    for i, word in enumerate(shown):
        cur = a + i == now; wd = d.textlength(word, F)
        d.text((x, 250), word, font=F, fill=(255, 255, 255, 255 if cur else 165), stroke_width=4, stroke_fill=(0, 0, 0, 200))
        if cur and word in KEY:
            box = (x - 14, 244, x + wd + 14, 336); d.rectangle(box, outline=(255, 190, 90, 255), width=3)
            for cx, cy in ((box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3])): d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(255, 190, 90, 255))
        x += wd + d.textlength(' ', F)
    im.save('%s/%05d.png' % (TMP, n))
# sound effects, made here from scratch (no downloaded files)
SR = 48000; T = np.arange(3 * SR) / SR; rng = np.random.default_rng(3); fx = np.zeros_like(T)
def part(a, b): m = (T >= a) & (T < b); return m, T[m] - a, b - a
def noise(n, k): x = rng.standard_normal(n + k); return np.convolve(x, np.ones(k) / k, 'valid')[:n]
m, u, d = part(0, .9); ph = 2 * np.pi * np.cumsum(560 + 25 * np.sin(2 * np.pi * 7 * u)) / SR
fx[m] += .10 * (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.minimum(1, u / .05) * (1 - u / d)          # wing whine
m, u, d = part(.55, 1.3); fx[m] += .55 * noise(len(u), 30) * np.sin(np.pi * u / d) ** 2                                   # whoosh into the skin
for hit in (.9, 1.55, 1.95): m, u, d = part(hit, hit + .08); fx[m] += .25 * noise(len(u), 4) * np.exp(-u * 70)           # needle ticks
m, u, d = part(0, 3); fx[m] += .07 * np.sin(2 * np.pi * 52 * u) + .04 * np.sin(2 * np.pi * 78 * u)                       # low hum
m, u, d = part(2.45, 3); fx[m] += .6 * np.sin(2 * np.pi * np.cumsum(90 * np.exp(-u * 4) + 38) / SR) * np.exp(-u * 4)     # boom: found it
for k in range(4): m, u, d = part(2.55 + k * .11, 2.63 + k * .11); fx[m] += .18 * np.sin(2 * np.pi * (500 + 900 * u / d) * u) * np.exp(-u * 40)  # sips
vv = np.zeros_like(T); vv[:min(len(v), len(T))] = v[:len(T)]; mix = vv / np.abs(vv).max() * .8 + fx * .55
sf.write(TMP + '/mix.wav', mix.astype('float32'), SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', TMP + '/%05d.png', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-t', '3', OUT], check=True)
import shutil; shutil.rmtree(TMP); print('DONE', round(tempo, 2))
