"""take -> times.json: start/end of every line and word (forced alignment).  align.py <take.wav> <times.json>"""
import sys, json, re, os, soundfile as sf, torch, torchaudio.functional as F; from scipy.signal import resample_poly; from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice.py')).read(); LINES = eval(src[src.index('LINES = [') + 8:src.index("]\nif __name__") + 1])
a, sr = sf.read(sys.argv[1]); z = torch.tensor(resample_poly(a, 16000, sr), dtype=torch.float32); z = (z - z.mean()) / (z.std() + 1e-7); M = 'facebook/wav2vec2-base-960h'; p = Wav2Vec2Processor.from_pretrained(M); m = Wav2Vec2ForCTC.from_pretrained(M).eval(); v = p.tokenizer.get_vocab()
words = [(w, i) for i, l in enumerate(LINES) for w in re.sub(r"[^A-Za-z' ]", ' ', l).split()]; T = '|'.join(w.upper() for w, _ in words)
with torch.no_grad(): lp = m(z[None]).logits.log_softmax(-1)
al, sc = F.forced_align(lp, torch.tensor([[v[c] for c in T]]), blank=v['<pad>']); sp = F.merge_tokens(al[0], sc[0].exp(), blank=v['<pad>']); k = len(a) / sr / lp.shape[1]; G = [[]]
for c, q in zip(T, sp): G.append([]) if c == '|' else G[-1].append(q)
W = [[w, round(g[0].start * k, 2), round(g[-1].end * k, 2), i, round(float(sum(q.score for q in g) / len(g)), 2)] for (w, i), g in zip(words, G)]
L = [[min(q[1] for q in W if q[3] == i), max(q[2] for q in W if q[3] == i)] for i in range(len(LINES))]
json.dump(dict(line=L, words=W, end=round(len(a) / sr + .6, 2)), open(sys.argv[2], 'w'))
for i, (s, e) in enumerate(L): print(i + 1, s, e, 'score', round(min(q[4] for q in W if q[3] == i), 2))
