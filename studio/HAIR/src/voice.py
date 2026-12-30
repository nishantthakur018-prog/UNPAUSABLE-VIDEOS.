"""Narrator take (Qwen3-TTS VoiceDesign). Run from a folder holding the model in m/tts:  voice.py <out dir> seed [seed..]"""
import sys, torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
I = ("A young man, bright energetic voice, close to the microphone, very clear English. A fast, fun short video narrator telling what happened in an experiment. "
     "Quick pace with no long pauses, playful, a surprised lift on the twist, cheeky at the end. Never shouting.")
LINES = ["Never cut your hair. Is this you?", "Nope. It quits way before that.", "Something keeps hitting stop.", "Meet the follicle, a tiny factory in your skin.",
    "Its cells push the hair up, about a centimetre a month.", "That hair isn't even alive.", "Then the factory shuts down, on purpose.",
    "First, it grows for two to six years. That's anagen.", "Catagen packs up for a few weeks. Telogen rests about three months. Then the hair falls.",
    "Fifty to a hundred a day. But each follicle has its own clock, so you never go bald all at once.", "Longer growth, longer hair. Your genes mostly set the timer.",
    "So does cutting make it grow faster?", "Snip. The factory didn't notice.", "The old tips, worn by sun and brushing, often snap first.",
    "Yet one woman's hair passed five and a half metres.", "Send this to your trims make it grow friend. So promise you will..."]
if __name__ == '__main__':
    for s in map(int, sys.argv[2:]):
        torch.manual_seed(s); w, sr = m.generate_voice_design(text=' '.join(LINES), language='English', instruct=I); sf.write('%s/take_%d.wav' % (sys.argv[1], s), w[0], sr); print(s, len(w[0]) / sr, flush=True)
