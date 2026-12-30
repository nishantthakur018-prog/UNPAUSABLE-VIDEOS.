"""Kokoro voiceover: tts.py <kit dir> [voice] [speed]  -> audio/vo.wav (sentences joined with short pauses)"""
import json, sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
kit = sys.argv[1]; voice = sys.argv[2] if len(sys.argv) > 2 else 'am_michael'; speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.12
k = Kokoro(os.path.join(kit, 'models/kokoro-v1.0.onnx'), os.path.join(kit, 'models/voices-v1.0.bin'))
out = []; sr = 24000
for i, s in enumerate(json.load(open('script.json'))):
    a, sr = k.create(s.replace('self destruct', 'self-destruct'), voice=voice, speed=speed, lang='en-us')
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 800): nz[-1] + 2400]
    out.append(a); out.append(np.zeros(int(sr * (0.32 if i != 1 else 0.55))))
sf.write('audio/vo.wav', np.concatenate([np.zeros(int(sr * 0.15))] + out), sr)
print('dur', sum(len(x) for x in out) / sr)
