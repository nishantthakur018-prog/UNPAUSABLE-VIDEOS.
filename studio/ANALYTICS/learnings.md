# Learnings log (newest at the bottom)

## 2026-12-17 — baseline before any posts
- ITO001 (controller, 90 s, 24 fps) is the reference build.
- Known weak spots to watch in analytics: headline text was sometimes small on long lines (fixed: big font up to 29 chars);
  label anchors can drift (check every label in stills); battery was hidden in the shell (keep parts out in the open).
- Hypotheses to test: hook as a question vs. a bold claim; 75 s vs. 90 s; stick read-out style "data HUD" boosts watch time.

## 2026-12-17 — build notes from ITO002 (keyboard)
- BUG FIXED: box() bakes its location into the mesh, so label anchors must use the world bbox centre (ito_core.export_labels now does).
- Translucent macro shots render ~3x slower (~3 s/frame); keep them short. ITO002 (2250 frames @30 fps) took ~75 min.
- Audio peak after AAC can overshoot: normalise mixes to 0.79 (≈ -2 dBFS) so the MP4 stays ≤ -1 dB.
- Keyboard ran 75 s (shorter than ITO001's 90 s) — compare retention once both have data.

## 2026-12-17 — "v2 style" sample S01 (gaming mouse) from Nishant's reference reel
- Reference breakdown: real-life POV hook + title banner in 1st second; persistent speed HUD (REAL SPEED / Nx SLOWER) +
  live counter; 120 BPM music, cuts every 1-2 beats, music drops in slow-mo; numbered question chapters in framed banners;
  CLICK! pops + REAL TIME ms counters; escalating finale 2/4/8/16 per second; ends on the opening shot (seamless loop).
- Built in S01 (SCRIPTS/ito_s01_mouse.py, ito_audio_s01.py, ito_post_s01.py; font Press Start 2P, OFL). Motion blur + DOF +
  x-ray shell. Render ~2.3 h for 60 s (translucent macros are slow: keep them short or lower samples).
- Pending Nishant's verdict before making v2 the default style for the daily builds.

## 2026-12-18 — morning run (no numbers)
- No stats this run: vidIQ analytics tools all cost 5 credits and the balance is 3 (renews 15 Jan). Delivery status only (free).
- Delivery: ITO001, mouse, PAU001 completed on all 3; V12 YT live, TikTok/IG scheduled 18 Dec 12:30/12:45; keyboard scheduled 18:00/18:15.
- Changes applied to PAU002: rule shown in frame 1 with the glass already filling; real-physics pour sound (pitch rises as the glass
  fills) so ears give a hint; hidden "YOU GOT IT" next to the rim on the 4 perfect frames; overflow splash + puddle as payoff.
- To test: does a 'sound tells you when' pause video get more replays/comments than the balloon? Compare once numbers come in.

## 2026-12-19 — morning run (no numbers)
- Still no stats: every vidIQ analytics tool costs 5 credits; credits saved per Nishant's rule. Delivery check (free): ITO001, mouse,
  PAU001, keyboard, V12 (YT+IG) all completed; V12 TikTok still reconciliationRequired; PAU002 TikTok/IG scheduled today 18:00/18:15, YT D858745KEfg done.
- ITO004 TV remote built in the cel style at 45 s (between the 38 s V12 and 60 s mouse) to test mid length.
- Applied: hook frame 1 = glove already pressing + LED flashing + "YOUR REMOTE FLASHES A LIGHT YOU CAN'T SEE";
  chapters as questions; live counters (CODE bits, FLASHES: n, TV: OFF/ON); interactive CTA in caption ("point it at your
  phone camera") to drive comments; loop ending returns to the opening shot.
- To test once numbers arrive: does a "try this at home" CTA raise comments vs. the plain "comment what to open next"?

## 2026-12-22 — morning run (no numbers, catch-up)
- Still no stats pulled (vidIQ analytics tools cost 5 credits each; saved). Delivery check (free): ITO004 remote 20 Dec live on all 3,
  PAU002 glass 19 Dec TikTok + IG completed. 21 Dec had no post (both runs failed on usage limit).
- PAU003 loading bar (20 s): applied the PAU002 recipe (rule in frame 1, rising-pitch sound that tracks the %, hidden "YOU GOT IT"
  on the 4 perfect frames) plus a joke payoff: the bar keeps going past 100% and the monitor overloads. Stalls at 24/47/87/99% add
  tension and fake-out moments. To test: does a "fake-out" build get more replays than a smooth build (glass)?
- ITO004b microwave (42 s): hook text now sits ABOVE the object and is full size on frame 1 (no pop-in on the first caption);
  four question chapters; live HUD pills (2.45 GHz, TEMP °C, PLATE: STOPPED/SPINNING). Cover = "HOT FOOD, COLD PLATE?" + "HOW?!".
- Build note: AAC overshoots ~3.5 dB on this SFX mix; mux with `alimiter=limit=0.6` (got -2.9 dB peak). Use it on every build.

## 2026-12-23 — morning run (no numbers)
- No stats pulled (vidIQ analytics tools cost 5 credits; saved). Free delivery check: ITO004b microwave YT 1ajFAkdjl-c uploaded,
  TikTok 18:00 + IG 18:15 still scheduled for today.
- PAU004 Christmas lights (20 s): same PAUSE recipe (rule in frame 1 with lights already on, bell blip per bulb whose pitch rises
  with the count, hidden "YOU GOT IT" by the star on the 4 perfect frames 361-364). New: a counter (n/24) instead of %, bulbs light
  in random order with 2 fake-outs (a bulb goes OFF again at 204 and 290), star only lights at 24/24, overload blink, then the star
  launches as a firework + "MERRY CHRISTMAS!" and the tree relights for a warm ending. Seasonal topic: compare against PAU002/003.

## 2026-12-25 - first real numbers (all three platforms)
- See AUTOPILOT.md 'What the numbers say' and scoreboard.csv. Main mistake: long explainers; viewers leave after 6-13 s.
- Change now: new videos 20-35 s, question in frame 1, looping end.

## 2026-12-25 - build notes from Going Down Part 3
- Cloud render works without Blender: `pip install bpy==5.3.1` in a venv; 540x960 at 12 spp ~17 s/frame on 2 cores (690 frames ~3.3 h).
- AgX turns bright emission pale/white: keep emission strengths around 1-2 for coloured glow (orange stays orange).
- ffmpeg alimiter needs `level=0`, otherwise it auto-normalises to 0 dB. Use `volume=1.3,alimiter=limit=0.6:level=0`.
- Floating needs visible lift (shadow gap): small rises read as "lying on the floor" in stills.

## 2026-12-26 - evening (Instagram only)
- "What if YOU..." space stories hold best of the 45 s videos: Jupiter 48% watched, 35% skip, 1,356 views in ~27 h. Asteroid ocean
  had our LOWEST skip rate ever (23%) in its first 6 h, but only 36% watched: the start works, the middle loses people.
- Christmas lights pause (20 s) at 72 h: 700 views, 61% skip, 29% watched. Pause-game format is done (niche change) and the data agrees.
- To test next: in 45 s what-if videos, add a re-hook ("and that's not the worst part") at about 15-20 s, where asteroid likely loses people.
  Check the asteroid's 72 h row on 29 Dec before deciding.

## 2026-12-30 - all four platforms, plus a look at the first 15 s of each video (chat, Nishant)
Data: vidIQ reports on 30 Dec. YouTube per-video numbers lag about 2 days. Follower counts for TikTok, IG and FB: not available.
Facebook views: Jupiter 1,469, Asteroid 1,446, Feet 267, Ghost ship 240, Darker square 217, False memory 8 (19 h).

| Video | IG skipped | First second | Big question on screen |
|---|---|---|---|
| Asteroid | 30% | bright Earth, camera moving | 1 s |
| Darker square | 30% | extreme close-up of an eye, then a face | none; the voice says "You think you're seeing the world exactly as it is" |
| Jupiter | 35% | red storm spinning, fills the frame | 1 s |
| False memory | 62% | a photo lying on a table, almost still for 1 s | 10 s |
| Ghost ship | 88% (only 40 views) | black fade-in, grey ship far away, a title and a date | none |

1. The opening decided the reach, not the topic. Ghost ship had our worst IG skip rate, but on YouTube those who stayed watched 41 of 54 s
   (75%) and it brought 2 subscribers from 242 views, our best rate. A good story behind a bad first second.
2. "What if YOU..." space films are the most reliable type: over 1,000 views on YouTube AND Facebook, both times.
3. Darker square got 15 shares, our record. It gives people something to test on a friend.
4. The middle is the next leak: Darker square kept 70% past the start but only 17 of 60 s were watched (IG).
   At 10-15 s it changes from the test to eye anatomy with labels.
5. TikTok gives most of our videos since 23 Dec 600-780 views, whatever the topic (about 270 for most before). To go higher it needs replays and shares.
6. Long films: Gravity has 5 views in 12 days. Too early to judge the ocean film, but it also opens on black and a far-away ship.
Small sample. Working rules, not proof.
ONE change to test next: big question on screen by 1 s, over a bright, moving close-up, in every new video.
