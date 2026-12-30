"""The chosen narrator (sample C), whole story in one take.  voice_c.py <out.wav>   (run from a folder holding the model in m/tts)"""
import sys, os, torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
H = os.path.dirname(os.path.abspath(__file__)); torch.set_num_threads(3); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
src = open(H + '/voice.py').read(); LINES = eval(src[src.index('LINES = [') + 8:src.index("]\nif __name__") + 1])
s2 = open(H + '/sample.py').read(); ns = {}; exec(s2[s2.index('PACE = '):s2.index('for k, i in')], ns)
LINES[4] = "Cells at the bottom multiply, harden, and get gently pushed up. About a centimetre, every month."
torch.manual_seed(11); w, sr = m.generate_voice_design(text=' ... '.join(LINES), language='English', instruct=ns['V']['C'], max_new_tokens=4096); sf.write(sys.argv[1], w[0], sr); print(round(len(w[0]) / sr, 1))
