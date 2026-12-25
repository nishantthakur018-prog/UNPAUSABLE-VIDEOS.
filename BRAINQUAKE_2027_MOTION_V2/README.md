# GIVE ME 2026 BACK, version 2

48 s, 1080×1920, 30 fps, H.264 + AAC. Final film: `output/final/GIVE_ME_2026_BACK_V2.mp4`.
Version 1 (42 s) is untouched in `../BRAINQUAKE_2027_MOTION/` and is the backup.

- `src/timeline.js`: the one master timeline. Every main move is `[start, duration, easing]`; the sound tools read the same file.
- `src/core.js`: the shared systems (real letter shapes in 3D, camera, lens blur, motion blur, particles, shards, neon lines, post).
- `src/scenes/`: one file per scene, s1 to s7. `src/glyphs.json` is made from the fonts in `assets/fonts` by `tools/build_glyphs.mjs`.
- `reports/`: what was wrong with version 1, the audio timeline, and the comparison.

Build: `npm run build`. Sound: `node tools/dump_cues.mjs`, `python tools/make_music.py assets/audio/music.wav`, `python tools/make_sfx.py`, `bash tools/mix.sh`, `bash tools/mix_no_music.sh` (effects only), then `python tools/check_audio.py`. Film: `bash tools/render_final.sh`.

Music and all sounds are made by the code in `tools/` (no samples, no downloads). Fonts: Inter and IBM Plex Mono (SIL Open Font License, texts in `assets/fonts`). Three.js and GSAP come from version 1.
The chat box, POST button and input field are drawn for the film. They are not a real app.
