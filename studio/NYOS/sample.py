"""30 s narrator sample: voice B, calm documentary delivery.  sample.py <out.wav>  (run from a folder holding the model in m/tts)"""
import sys, torch, soundfile as sf; from qwen_tts import Qwen3TTSModel
torch.set_num_threads(1); m = Qwen3TTSModel.from_pretrained('m/tts', device_map='cpu', dtype=torch.bfloat16); torch.manual_seed(13)
TEXT = ("This lake can kill you without touching you. In August 1986 it killed about one thousand seven hundred people in a single night. "
        "There was no fire. No flood. No blast that flattened houses. Many of them never even woke up. So what came out of the water?")
VOICE = ("A man in his late twenties with a warm, clear, friendly voice, close to the microphone. Medium-deep, mature, calm and serious investigative documentary narrator. "
         "Slower, unhurried pace with natural pauses, controlled emotion, quiet suspense, never dull, never shouting.")
w, sr = m.generate_voice_design(text=TEXT, language='English', instruct=VOICE); sf.write(sys.argv[1], w[0], sr); print('LENGTH', round(len(w[0]) / sr, 1))
