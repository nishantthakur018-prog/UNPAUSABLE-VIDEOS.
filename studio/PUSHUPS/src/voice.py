"""Narrator for the push-up video (voice B, chosen by Nishant).  voice.py <out.wav>   (run from a folder holding the model in m/tts)"""
import sys, os
LINES = ["A hundred push-ups. You just lifted five tonnes.", "Each one presses about seventy percent of you.", "Now do that every day. What does your body do about it?",
    "Your chest, triceps and front shoulders take the load. Your core holds the line.", "As they tire, they get a message: be ready for this.",
    "The building happens afterwards. And in week one, much of your progress is your nerves learning the move.", "But here's the twist. Easier doesn't mean bigger.",
    "After a month you may manage more. How much depends on where you started, your food and your sleep.", "Then a hundred stops being hard. No new challenge, slower progress.",
    "And there's a catch. Skip recovery, push through pain, and shoulders, elbows and wrists can pay.", "Work is the signal. Rest is when you answer.",
    "Would you try it? Send this to your more is better friend, before they do."]
if __name__ == '__main__':
    import torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(3); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16)
    VOICE = ("A man in his late twenties with a warm, clear, friendly voice, close to the microphone. High energy short-video narrator: fast, excited and gripping from the first word, "
             "strong emphasis, rising curiosity, dramatic drop before each twist. Still clear, not shouting.")
    torch.manual_seed(int(os.environ.get("SEED", 11))); w, sr = m.generate_voice_design(text=' '.join(LINES), language='English', instruct=VOICE, max_new_tokens=4096); sf.write(sys.argv[1], w[0], sr); print('LENGTH', round(len(w[0]) / sr, 1))
