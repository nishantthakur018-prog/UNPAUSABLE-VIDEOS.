import sys, numpy as np, torch, torchaudio, soundfile as sf, librosa; S = sys.argv[1]; torch.set_num_threads(4)
if len(sys.argv) < 3:
    b = torchaudio.pipelines.HDEMUCS_HIGH_MUSDB_PLUS; m = b.get_model().eval()
    y, sr = sf.read(S + '/a44.wav', dtype='float32'); x = torch.from_numpy(y.T)[None]; r = x.mean(); d = x.std()
    with torch.no_grad(): o = m((x - r) / d)[0] * d + r
    src = dict(zip(m.sources, o)); bg = sum(v for k, v in src.items() if k != 'vocals')
    sf.write(S + '/novoice.wav', bg.T.numpy(), sr); sf.write(S + '/voice.wav', src['vocals'].T.numpy(), sr); print('SEPARATED')
from transformers import ASTFeatureExtractor, ASTForAudioClassification, ClapModel, ClapProcessor
y, _ = librosa.load(S + '/novoice.wav', sr=16000); n = 'MIT/ast-finetuned-audioset-10-10-0.4593'; fe = ASTFeatureExtractor.from_pretrained(n); m = ASTForAudioClassification.from_pretrained(n).eval()
L = ['a whoosh transition sound effect', 'a deep boom impact hit', 'a riser building tension', 'a camera shutter click', 'keyboard typing', 'a pop sound effect', 'a ding notification chime', 'a finger snap', 'a glitch static noise', 'crowd of people', 'fire burning and explosions', 'city traffic', 'a clock ticking', 'dramatic background music', 'a magical shimmer sparkle', 'footsteps', 'wind blowing', 'a dark low drone']
c = ClapModel.from_pretrained('laion/clap-htsat-unfused').eval(); cp = ClapProcessor.from_pretrained('laion/clap-htsat-unfused')
for a in np.arange(0, len(y) / 16000 - 1, 2.0):
    s = y[int(a * 16000):int((a + 2) * 16000)]
    with torch.no_grad():
        p = torch.sigmoid(m(**fe(s, sampling_rate=16000, return_tensors='pt')).logits)[0]
        q = c(**cp(text=L, audios=librosa.resample(s, orig_sr=16000, target_sr=48000), sampling_rate=48000, return_tensors='pt', padding=True)).logits_per_audio.softmax(-1)[0]
    A = ', '.join('%s %.2f' % (m.config.id2label[int(i)], p[i]) for i in p.topk(3).indices if p[i] > .08)
    B = ', '.join('%s %.2f' % (L[int(i)], q[i]) for i in q.topk(2).indices)
    print('T %2d-%2d  %4.0fdB | %s | %s' % (a, a + 2, 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-6), A, B), flush=True)
