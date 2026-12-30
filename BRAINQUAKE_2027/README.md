# BRAINQUAKE: THE LAST CONVERSATION OF 2026
75 s, 1080x1920, 30 fps. POV motion design + kinetic type + beat sync. Renderer: HyperFrames. Motion: GSAP. 3D: Three.js. Sound: Python + FFmpeg.

**The film:** `output/final/BRAINQUAKE_THE_LAST_CONVERSATION_OF_2026.mp4`

## Swap in the real song
The music now is an ORIGINAL TEMPORARY track made for this film. To use a track you have the rights to:
1. Save it as WAV, cut so its main drop lands near 62 s: `assets/audio/song.wav`
2. `python tools/analyze_audio.py assets/audio/song.wav` (finds the beats and writes `beat_map.json`; the whole film re-times itself)
3. `npm run build && node tools/dump_cues.mjs && python tools/make_sfx.py && tools/mix.sh assets/audio/song.wav`
4. Delete `output/previews/parts`, then run `tools/render_final.sh`

If the song is not 120 BPM the film length changes with it: set `data-duration` (twice) and the `duration: 75` in `index.html`, and the times in `render_final.sh` and `mix.sh`, to the length `dump_cues.mjs` prints. Steps 2 to 4 were tested only with the temporary track.
Easier: post with the song added inside Instagram/TikTok and turn the original sound down.

## Folders
`src/` engine and one file per scene - `assets/` fonts, logo, audio, beat map - `tools/` audio and render scripts - `reports/` direction sheets and quality check - `output/`
Python needs: numpy scipy soundfile librosa.
