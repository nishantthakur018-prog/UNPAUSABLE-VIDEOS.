"""Narrator samples: the opening, three calm voices.  sample.py <out dir>   (run from a folder holding the model in m/tts)"""
import sys, torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
TEXT = ("Never cut your hair. ... Is this you? ... Nope. Your hair quits way before that. ... Something up there keeps hitting stop. ... "
        "Meet the follicle. ... A tiny factory, under your skin. ... Cells at the bottom multiply, harden, and get gently pushed up. ... About a centimetre, every month.")
PACE = " Speaks slowly and unhurried, with a relaxed breath between sentences, clearly explaining each idea as if the listener is discovering it. Smooth, soothing and satisfying to hear, gentle smile in the voice, never rushed, never flat."
V = dict(A="A man in his forties with a deep, warm, velvety voice, close to the microphone, like a calm science documentary narrator at night." + PACE,
         B="A woman in her thirties with a soft, warm, silky voice, close to the microphone, like a kind storyteller sharing something wonderful." + PACE,
         C="A man in his late twenties with a mellow, friendly, gentle voice, close to the microphone, like explaining something fascinating to a good friend." + PACE)
for k, i in V.items():
    torch.manual_seed(11); w, sr = m.generate_voice_design(text=TEXT, language='English', instruct=i); sf.write('%s/voice_%s.wav' % (sys.argv[1], k), w[0], sr); print(k, round(len(w[0]) / sr, 1), flush=True)
