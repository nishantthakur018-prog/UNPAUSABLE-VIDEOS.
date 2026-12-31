# Style learned from Nishant's reference (@zackdfilms short, 54 s). Copy the style, never their content.
- Story: one yes/no question, answer held to the last 3 s. New picture every 1.5-3 s.
- Hook: a hand holds a glowing object up close, then a character walks in and takes it; small camera turn at 3 s.
- Look: realistic 3D people (we use Microsoft Rocketbox, MIT; Nishant chose Male_Adult_01), plain teal-blue studio, soft light; dark red world for the "bad future".
- Captions: 1-3 words, white bold with dark edge, at about 70% height.
- Nishant rejected: simple ball-and-tube characters ("face and all looks horrible").
- Still missing: motion blur, lively face and body movement, voice, sound.
- Code: `hook/blender/hook_real.py`, `finish.sh`. Test clip: `hook/hook_3s_real.mp4`.

## Full study (frames every 0.5 s, voice and sound measured; nothing was listened to)
**Voice:** about 2.5 words a second, first word at 0.0, 0.3-0.9 s pauses before each new idea. Starts with the famous object, no greeting.
**Sound:** loud all the way (about -17 dB), short dips just before turns (9 s, 34 s, 39 s, 46 s). Sharp hits cluster at the hook (1-3 s), TV (4-8 s), snap/dust (22-29 s), typing (31-35 s), waiting (42-49 s). Which sound each is: needs ears.
**Colour:** studio blue #5d9eb9 (screen/answer world). Bad future: dark red #892e30 over near-black #150d09. After the snap: bright grey-white street, then cyan sky = relief. White flash at 21 s and 29.5 s to change worlds.
**Camera:** never still. Push-ins on the screen (6-8 s), slow fly over crowds (13-16 s), crane from crowd to hero (15-17 s), whip with blur between objects, extreme close-up on the last answer (51-52 s).
**Cuts by part:**
| s | picture |
|---|---|
| 0-3 | hand gives object to character |
| 3-8 | friend and old TV show the problem; text box types above; push into TV |
| 8-16 | burning city, marching crowd, traffic from above (dark red) |
| 16-21 | character puts on glove, low close angle |
| 21-29 | white flash, people turn to dust, city turns bright |
| 29-33 | same object to two other characters (blue studio again) |
| 33-38 | over-shoulder typing, question types on screen |
| 38-43 | each answers with a floating label: No, No |
| 43-51 | waiting: man leans back, typing dots, character tries glove |
| 51-52 | huge "Yes", ends at once |
**Always:** something types, glows or moves inside each shot; labels float above heads; one main thing per shot, large.

## Sound map (machine guess: voice removed with Demucs, then AST + CLAP; confirm by ear)
- Music bed under the whole video, quiet, well below the voice.
- 0-2 ding/shimmer on the object; 4-12 low dark drone; 20-22 whoosh (snap, white flash); 22-28 crackle/glitch (dust);
  28-32 ding/chime (new world, new characters); 32-50 clock-like ticks and some typing (waiting); 52-54 deep boom on "Yes".
- Tool to redo it: `listen.py` idea = torchaudio HDEMUCS_HIGH_MUSDB_PLUS, MIT/ast-finetuned-audioset, laion/clap-htsat-unfused.
