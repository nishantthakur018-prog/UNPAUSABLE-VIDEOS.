"""Three livelier takes of the opening.  sample.py <out dir>   (run from a folder holding the model in m/tts)"""
import sys, torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
TEXT = ("A hundred push-ups. You just lifted five tonnes! Each one presses about seventy percent of you. Now do that every day. What does your body do about it? "
        "But here's the twist. Easier doesn't mean bigger.")
BASE = "A man in his late twenties with a warm, clear, friendly voice, close to the microphone. "
V = dict(A=BASE + "Lively and confident science storyteller: brisk, bright pace, punchy emphasis on the surprising words, short pauses, a smile in the voice. Never sleepy, never flat.",
         B=BASE + "High energy short-video narrator: fast, excited and gripping from the first word, strong emphasis, rising curiosity, dramatic drop before each twist. Still clear, not shouting.",
         C=BASE + "Cinematic documentary narrator with drive: medium-fast, intense and suspenseful, firm and powerful delivery, leans hard into the key words, quick dramatic pauses.")
for k, i in V.items():
    torch.manual_seed(11); w, sr = m.generate_voice_design(text=TEXT, language='English', instruct=i); sf.write('%s/live_%s.wav' % (sys.argv[1], k), w[0], sr); print(k, round(len(w[0]) / sr, 1), flush=True)
