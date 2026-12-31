# Mosquito button: 3 s hook
- Target: motion of 0-3.2 s of Nishant's reference recording (@zackdfilms short). Our own art; nothing from the reference is used in the video.
- Code: `src/shots.js` (scene + timing). Engine from the zach-d-films skill. Render: `GL=swiftshader node render.mjs video out.mp4 30` (needs `npm install three@0.170 @fontsource/montserrat` and playwright).
- Fidelity: motion-faithful, checked by eye side by side (`compare.png`), no pixel scoring. No sound yet.
| time | motion |
|---|---|
| 0-0.35 | hand holds the button up, mosquito under it drops away |
| 0.35-1.2 | green outline on, button turns flat and grows, hand moves to the right side |
| 1.2-1.55 | scientist walks in, button lands in their arms |
| 1.5-1.85 | hand leaves to the right |
| 2.3-2.95 | red button glows |
| 2.85-3.2 | camera turns to the side and moves closer |
