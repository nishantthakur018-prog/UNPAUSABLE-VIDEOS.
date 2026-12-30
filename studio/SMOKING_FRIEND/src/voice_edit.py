"""take -> clean narration: keeps every spoken line untouched, removes noises between lines, sets the pauses. Writes voice.wav + times.json
voice_edit.py <take.wav> <out dir>"""
import sys, json, numpy as np, soundfile as sf, torch, torchaudio.functional as F
from scipy.signal import resample_poly, butter, sosfiltfilt; from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
a, sr = sf.read(sys.argv[1]); a = a if a.ndim == 1 else a.mean(1); O = sys.argv[2]
# start, end in the take, pause after it (s), words, line number
Q = [(0.0, 3.66, .42, "Your friend thinks one hundred cigarettes won't be a big deal", 0), (5.40, 7.78, .50, "His body has a very different opinion", 1), (8.24, 11.48, .38, "Imagine he actually tried to smoke them in one sitting", 2), (12.05, 13.94, .50, "What would happen inside his body", 2),
     (15.42, 19.88, .42, "First his body would face a huge exposure to toxic smoke and nicotine", 3), (20.44, 22.44, .62, "And his lungs definitely aren't impressed", 3), (24.60, 30.74, .75, "Nicotine can overstimulate his nervous system causing nausea dizziness and a racing heartbeat", 4), (31.70, 34.30, .95, "But nicotine isn't the only thing entering his body", 5),
     (35.05, 39.72, .85, "Something in that smoke can actually interfere with how your blood carries oxygen", 6), (40.54, 45.28, .70, "Carbon monoxide can bind to hemoglobin in his blood making it harder to carry oxygen", 7), (46.05, 47.88, .55, "And that's not even the full story", 8), (48.64, 54.00, .62, "Tobacco smoke contains thousands of chemicals including many that can cause cancer", 8),
     (54.50, 57.86, .50, "So if your friend thinks this is a good idea remind him", 9), (58.45, 61.05, .85, "Your body is not a laboratory experiment", 9), (62.40, 63.44, .45, "Don't start smoking", 10), (64.27, 67.38, .48, "If you already smoke getting help to quit is worth it", 10), (68.08, 70.05, 0, "Send this to that one friend", 10)]
pre = .10; out = [np.zeros(int(pre * sr))]; pos = pre; seg = []; fd = int(.018 * sr)
for s, e, g, w, l in Q:
    x = a[int(s * sr):int(e * sr)].copy(); x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd); seg.append((pos, w, l, x)); out += [x, np.zeros(int(g * sr))]; pos += len(x) / sr + int(g * sr) / sr
y = np.concatenate(out); sf.write(O + '/voice.wav', y, sr, subtype='PCM_16')
M = 'facebook/wav2vec2-base-960h'; p = Wav2Vec2Processor.from_pretrained(M); m = Wav2Vec2ForCTC.from_pretrained(M).eval(); v = p.tokenizer.get_vocab(); L = {}; W = []
for s0, t, l, x in seg:
    z = torch.tensor(resample_poly(x, 16000, sr), dtype=torch.float32); d = len(z) / 16000; z = (z - z.mean()) / (z.std() + 1e-7)
    with torch.no_grad(): lp = m(z[None]).logits.log_softmax(-1)
    T = '|'.join(t.upper().split()); al, sc = F.forced_align(lp, torch.tensor([[v[c] for c in T]]), blank=v['<pad>']); sp = F.merge_tokens(al[0], sc[0].exp(), blank=v['<pad>']); k = d / lp.shape[1]; ws = [[]]
    for c, q in zip(T, sp): ws.append([]) if c == '|' else ws[-1].append(q)
    w = [[n, round(s0 + q[0].start * k, 2), round(s0 + q[-1].end * k, 2), l] for n, q in zip(t.split(), ws)]; W += w; b = L.setdefault(l, [w[0][1], 0]); b[1] = w[-1][2]
def f(word, line, nxt=None):
    i = [i for i, q in enumerate(W) if q[0].lower() == word and q[3] == line]; i = [j for j in i if nxt is None or W[j + 1][0].lower() == nxt]; return W[i[0]][1]
K = dict(what=f('what', 2), sitting=f('in', 2), his=f('his', 1), big=f('big', 0), and_lungs=f('and', 3, 'his'), causing=f('causing', 4), dizzi=f('dizziness', 4), and_racing=f('and', 4, 'a'), only=f('only', 5), bind=f('bind', 7), harder=f('harder', 7), including=f('including', 8), remind=f('remind', 9), your_body=f('your', 9, 'body'), if_you=f('if', 10), send=f('send', 10), something=f('something', 6), interfere=f('interfere', 6))
json.dump(dict(line=[L[i] for i in sorted(L)], word=K, end=round(pos + .95, 2), words=W), open(O + '/times.json', 'w'), indent=0); print(len(y) / sr, {k: v for k, v in L.items()}, K)
