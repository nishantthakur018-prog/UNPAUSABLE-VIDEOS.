# Previews, 26 Dec 2026 (waiting for approval, no final render yet)
- PREVIEW 1: the experiment, 0 to 20.5 s. PREVIEW 2: eye, retina, optic disc, nerve, brain. PREVIEW 3: whole film, 52 s.
- Low cost on purpose: 720x1280. The 3D was drawn at 360x640, 8 samples, 15 pictures a second, so it looks softer and less smooth than the final. The final must be rendered fresh at 1080x1920, 30 pictures a second.
- The test: same measured layout as the first version. The dot is never moved or faded before 20.5 s. NOT yet tried by a person on a phone.
- Brain shape: a standard brain surface from the nilearn package (FreeSurfer fsaverage5, check the licence before the final, or use the channel's own brain model). It has no cerebellum.
- Everything else (eye, retina, cells, nerve, sound, music) was made for this film. Voice: Kokoro am_fenrir, the channel voice.

## Final render, after approval
`GPU=CUDA SPP=64 RES=1080x1920 STEP=1 python tools/scene.py frames 612 1330` (or GPU=OPTIX if the card supports it), then `FRAMES=frames STEP=1 node tools/render.mjs video 0 1 out`, then join with audio/mix.wav. Skips finished pictures, so it can be stopped and started again. Not tested on the GTX 1650 yet: test one picture first.
