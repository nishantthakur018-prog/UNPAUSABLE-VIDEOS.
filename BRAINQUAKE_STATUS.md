# BRAINQUAKE STATUS (updated 30 Dec 2026)
Read this first in a fresh session. Update after each stage. Keep it under one page.

## Now
- Stage: smoking film finished. No new video started.
- Next action: Nishant says yes/no to putting the smoking film's YouTube queue entry on `main`. Then: pick the next topic.

## Done
- `studio/SMOKING_FRIEND`: final 1080x1920, 30 fps, 65.6 s. TikTok, Instagram, Facebook scheduled 14 Jan 15:00 Berlin. YouTube = draft (row ready in `studio/AUTOPILOT.md` on branch `claude/lucid-volta-jeup4q`, not on main).
- `studio/WHAT_IF_SUN`: final. TikTok, Instagram, Facebook scheduled 11 Jan. YouTube in the queue for 31 Dec.
- Next free posting day: 15 Jan.

## Reusable assets (do not rebuild)
- Cartoon friend, desk room, X-ray body, lungs, heart, brain, nerves, blood vessel, hemoglobin: `studio/SMOKING_FRIEND/src` (friend.py, kit.py, anatomy.py, film.py) and `blend/`.
- Captions and titles: `src/titles.py`. Sound and music: `src/sound.py`. Fonts: `assets/fonts/`.
- Sun, Earth and space scenes: `studio/WHAT_IF_SUN/src`.
- Texts and tags: `studio/SEO`. Hook rules: `studio/HOOK_RULES.md`. Posting and queue: `studio/AUTOPILOT.md`.

## Open problems
- Nishant's PC is seen (Downloads folder) but does not accept cloud sessions, so renders run here without a graphics card (about 13 s per frame, 6-7 h for 65 s).
- Speech check heard "a racing heartbeat" (about 26 s) as "erasing heartbeat". Needs a human ear.

## Creative decisions
- Same fictional friend, Midnight/Navy/Cyan/Violet/Amber/Ice colours, Space Grotesk / Inter / IBM Plex Mono.
- Final render: Cycles, 6 samples, 1080 px (12 samples looked the same). Loudness -14 LUFS.
- Instagram files must stay under 100 MB (CRF 21 works).

## Production mode (Nishant, 30 Dec 2026)
1. Stages: script > storyboard stills > low-res preview > final render > schedule. Do one approved stage, check it, update this file, then wait.
2. No final render before the preview is approved. Re-render only the affected scene.
3. Reuse assets and scripts. Never rebuild a finished scene without a reason. Do not reread or print whole files.
4. Before a stage: inputs, existing assets, files to change, expected output. After: check real files (size, fps, length, sound), report errors.
5. Models: Sonnet for Blender, animation, audio, files, debugging, rendering. Haiku for small mechanical jobs. Opus only for hard decisions.
6. Graphify only where it helps to find code.
7. Short reports. Ask only before deleting, expensive work or big creative changes.
