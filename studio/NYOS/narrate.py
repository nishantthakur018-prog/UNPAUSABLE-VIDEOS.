"""Full narration, voice B calm (same VOICE text and seed as the approved sample).  Run from the folder holding m/tts:
narrate.py <SCRIPT.md> <out dir>   Skips chunks that already exist, then writes narration.wav and times.json"""
import sys, os, re, json, numpy as np, soundfile as sf
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
VOICE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sample.py')).read(); VOICE = ''.join(re.findall(r'"([^"]*)"', VOICE[VOICE.index('VOICE = ('):VOICE.index('w, sr =')]))
body = open(src).read(); body = body[body.index('### 0:00'):body.index('\n## Titles')]
chunks = []; chapter = ''
for line in body.split('\n'):
    line = line.strip()
    if line.startswith('###'): chapter = line.split(' ', 2)[2]; continue
    line = line.replace('[End card]', '').strip()
    if not line or line.startswith('['): continue
    s = re.split(r'(?<=[.?!])\s+', line); cur = ''
    for x in s:                                   # short chunks keep the voice clear
        if cur and len((cur + ' ' + x).split()) > 45: chunks.append((chapter, cur)); cur = x
        else: cur = (cur + ' ' + x).strip()
    chunks.append((chapter, cur))
todo = [i for i in range(len(chunks)) if not os.path.exists('%s/%03d.wav' % (out, i))]
if todo:
    import torch; from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
    for i in todo:
        torch.manual_seed(13); w, sr = m.generate_voice_design(text=chunks[i][1], language='English', instruct=VOICE); sf.write('%s/%03d.wav' % (out, i), w[0], sr); print('CHUNK', i + 1, 'of', len(chunks), round(len(w[0]) / sr, 1), flush=True)
parts, times, t, prev = [], [], 0.0, None
for i, (ch, text) in enumerate(chunks):
    w, sr = sf.read('%s/%03d.wav' % (out, i)); gap = 0 if prev is None else (1.4 if ch != prev else .55); prev = ch
    parts += [np.zeros(int(gap * sr)), w]; t += gap; times.append({'i': i, 'chapter': ch, 'start': round(t, 2), 'end': round(t + len(w) / sr, 2), 'text': text}); t += len(w) / sr
sf.write(out + '/narration.wav', np.concatenate(parts), sr); json.dump(times, open(out + '/times.json', 'w'), indent=1); print('NARRATION DONE', round(t, 1), 'seconds', len(chunks), 'chunks')
