"""Narrator take (Qwen3-TTS VoiceDesign). Run from a folder holding the model in m/tts:  voice.py <out dir> seed [seed..]"""
import sys, torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
I = ("A young man, bright energetic voice, close to the microphone, very clear English. A fast, fun short video narrator telling what happened in an experiment. "
     "Quick pace with no long pauses, playful, a surprised lift on the twist, cheeky at the end. Never shouting.")
LINES = ["Never cut your hair. Is this you?", "Nope. Your hair quits way before that.", "Something up there keeps hitting stop.", "Meet the follicle. A tiny factory under your skin.",
    "Cells at the bottom multiply, harden, and get pushed up. About a centimetre a month.", "The hair you can see? It isn't even alive.", "Then one day, the factory shuts down. On purpose.",
    "First it grows, usually for two to six years. That's anagen.", "Catagen is a few weeks of packing up. Telogen is about three months of rest. Then the old hair falls out.",
    "Fifty to a hundred a day. But every follicle has its own clock, so you never go bald all at once.", "A longer growth phase means longer hair. Your genes mostly set that timer.",
    "So cutting it makes it grow faster, right?", "Snip. The factory didn't even notice.", "And the tips are the oldest part. After years of sun and brushing, many snap first.",
    "Yet one woman's hair measured over five and a half metres.", "Send this to your trims make it grow friend. So go on, promise you will..."]
if __name__ == '__main__':
    for s in map(int, sys.argv[2:]):
        torch.manual_seed(s); w, sr = m.generate_voice_design(text=' '.join(LINES), language='English', instruct=I); sf.write('%s/take_%d.wav' % (sys.argv[1], s), w[0], sr); print(s, len(w[0]) / sr, flush=True)
