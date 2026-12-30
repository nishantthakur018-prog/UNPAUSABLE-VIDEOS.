# How to build it
1. `python src/maps.py CACHE` (cloud + Sun surface maps)
2. `src/city.py P/city 32 1200` (also with `CAM=tele`), `src/valley.py P/valley 32 1200`, `src/crop.py P/crop 40 1200` (Blender: sun, sky and artificial light saved apart). `src/walkers.py` made `assets/people`.
3. `python src/film.py CACHE P assets/people OUT 1080 seq 0 1890 1` (one JPG per frame; `stills 0,1,3` for tests)
4. `python src/sound.py audio/narrator_take.wav SND` (voice, music, places, hits, mix)
5. ffmpeg: frames at 30 fps + `SND/mix.wav`.

Everything is made here: the sound is numpy, the narrator is Qwen3-TTS VoiceDesign (Apache-2.0), fonts are OFL, Earth textures are NASA (see WOW_SIGNAL).
Reusable: Sun, Earth and stars (`space.py`), orbit and light-front drawing (`film.py`), city, lake valley, crops, walkers.
