# BRAINQUAKE: Give me 2026 back
42 s, 1080x1920, 60 fps. Minimal motion-design New Year film: one object passed from scene to scene.
Renderer: HyperFrames. Drawing: canvas, every frame a pure function of time, real sub-frame motion blur. Sound: original, synthesised in Python, mixed with FFmpeg.

**The film:** `output/final/GIVE_ME_2026_BACK.mp4`

| Time | What happens | What carries over |
|---|---|---|
| 0 | 23:58, Dec 31. Zoom into the box, type "Give me 2026 back." | the send button |
| 6.0 | The button becomes the message. Answer: "I can't." | the full stop |
| 9.6 | DROP. The full stop bursts into 365 dots. "365 chances." "How many did you use?" | the dots squeeze into a bar |
| 13.8 | 2026: 99%... 100% | the bar opens into a new world |
| 15.0 | "What did you put off?" Words become dots, dots become apps, each marked Tomorrow | the apps merge into one button |
| 19.8 | "Tomorrow" is tapped again and again, then "morrow" falls off and it becomes "Today" | the button fills the screen |
| 24.0 | 3, 2, 1 | the last number closes to a spark |
| 26.4 | 2026 rolls over to 2027. Happy New Year | 2027 squeezes into a text cursor |
| 30.0 | "In 2027, I will call / start / finish / try", then a blank. Your turn | the Post button |
| 37.8 | BRAINQUAKE | |

Edit: words and times are in `src/cues.js`, drawing is in `src/main.js`.
Rebuild (Python needs numpy scipy soundfile): `npm run build && node tools/dump_cues.mjs && python tools/make_music.py assets/audio/music.wav && python tools/make_sfx.py && tools/mix.sh && rm -rf output/parts && tools/render_final.sh`
Use another song: `tools/mix.sh song.wav` (100 BPM, drop at 9.6 s and lift at 26.4 s fit the picture).
