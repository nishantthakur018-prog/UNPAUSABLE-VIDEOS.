# BRAINQUAKE STATUS (updated 31 Dec 2026)
Read this first in a fresh session. Update after each stage. Keep it under one page.

## Now
- Stage: smoking film and 100 push-ups video finished. Lake Nyos long documentary in production (narration done).
- Hair: the 29 s film stays scheduled 15 Jan (1 Jan run uploads it to YouTube). The 71 s version was deleted on Nishant's word.
- Next action: Lake Nyos final is ready; Nishant decides when and where to post it. Push-up: YouTube upload still pending (see handoff below).

## Done
- `studio/SMOKING_FRIEND`: final 1080x1920, 30 fps, 65.6 s. TikTok, Instagram, Facebook scheduled 14 Jan 15:00 Berlin. YouTube 06poNzc8BUE uploaded 31 Dec, goes live 14 Jan 15:00.
- `studio/WHAT_IF_SUN`: final. TikTok, Instagram, Facebook scheduled 11 Jan. YouTube ZRVhPd2rZU4 uploaded 31 Dec, live 11 Jan.
- Hair film: scheduled 15 Jan on TikTok/IG/FB; YouTube upload on 1 Jan. Next free posting day: 16 Jan.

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

## Push-up video (30 Dec)
- Plan, test pictures and test clips done. Narrator: voice B (seed 13, sped up 1.12x), 61 s, sent to Nishant, waiting for approval.
- Next: captions, music, sound effects, small preview of the whole video, approval, final render.

## Hair video (30 Dec)
- Full-quality final ready: studio/HAIR/final/ (1080x1920, 30 fps, 71 s, -15.5 LUFS, -1.3 dBTP). Sent to Nishant. NOT scheduled; waiting for their OK.
- When posting, put the music credit lines from studio/HAIR/audio/CREDITS.md in the caption.
- 31 Dec: small preview (360x640, 61.5 s, all 18 shots, captions, music, effects) sent to Nishant. Waiting for comments before the 1080x1920 render.
- 31 Dec: Nishant listened and approved the preview ("everything is perfect"). Full 1080x1920 render running (studio/PUSHUPS/src/final.sh). Not scheduled.

## Lake Nyos long video (31 Dec)
- Script + approval package: studio/NYOS/ (music: 4 Scott Buckley tracks saved). Next, after the push-up render: narrator sample, 5 hero shots, caption preview. No full production before Nishant approves.

## Push-up video: FINISHED (31 Dec 2026)
`studio/PUSHUPS/final/BRAINQUAKE_100_pushups_1080x1920.mp4` (61.5 s, -15.1 LUFS, -1.4 dBTP). Not scheduled; waits for Nishant. Credits: `studio/PUSHUPS/CREDITS.md`.
Lake Nyos: map/transition sample sent; waits for Nishant's OK on the look.

## Push-up post (31 Dec 2026)
TikTok, Instagram, Facebook: SCHEDULED 16 Jan 2027 15:00 Berlin. postId d4ecb01a-fa9d-448d-b5b8-af4f226020f9.
YouTube: saved draft only (publicationId c661ea83-584c-40b2-9ec2-b3dd0db9d9d6, publishAt 2027-01-16T15:00+01:00, public). Today's 3 uploads were used; publish it after 09:00 Berlin on 1 Jan or later.

## Hair video, 71 s version: DELETED (31 Dec 2026, Nishant)
Never schedule or post it. The separate 29 s version stays scheduled 15 Jan 2027.

## Lake Nyos: PRODUCTION STARTED (31 Dec 2026)
Look approved by Nishant ("yes"): dark mystery 3D main; paper collage investigation chapter; flat 2D science without faces; satellite briefing for location/cloud; short watercolour aftermath.
Now: full narration (`studio/NYOS/narrate.py`, chunks in scratchpad nyos/vo). Next: check voice, chapter times, scenes per chapter, music, SFX, captions, render straight into ffmpeg (disk is small).

## Handoff for a new chat (31 Dec 2026)
- Skills saved in `.claude/skills/` (Blender lite set, reanimate, motionmaxxing). Not saved: WhisperX, OpenMontage, mcp-for-blender (install again if needed).
- Pending: upload push-up video to YouTube (postId d4ecb01a-fa9d-448d-b5b8-af4f226020f9, publicationId c661ea83-584c-40b2-9ec2-b3dd0db9d9d6, 16 Jan 15:00 Berlin, public).
- Lake Nyos: narration DONE (12 min 10 s), saved in `studio/NYOS/audio/narration.mp3` + `times.json`; transcript check OK, not yet listened to. NEXT: build scenes per chapter (look in `studio/NYOS/APPROVAL.md`, no faces on molecules), music, SFX, captions, render straight into ffmpeg.
- Idea waiting for Nishant: "Would you press a button that deletes every mosquito?" short.

## Lake Nyos preview (31 Dec 2026)
All scenes built (`studio/NYOS/film.py`, `scenes.py`, `kit2d.py`, `plates.py`, `mix.py`). Narration re-recorded (old file was never saved) and now in git: `audio/narration.mp3`.
Preview 360p, 12 min 14 s, sent for approval. Not final, not scheduled. 3D plates and preview live in the scratchpad: `plates.py <dir> bulge 75`, `plates.py <dir> stills`.
Final: `mix.py`, then `K=1.5 PLATES=<dir> film.py audio/times.json video out.mp4 mix.wav 30` (bulge plates should be re-rendered at 1920 first).

## Lake Nyos extras (31 Dec 2026)
Hooks, thumbnails and a 4.4 s paper-collage teaser: `studio/NYOS/YOUTUBE_PACK.md`. Thumbnail chosen: C (`thumbs/thumb-c.jpg`). Teaser not posted or scheduled. Preview of the long video still waits for Nishant.

## Lake Nyos FINAL (1 Jan 2027)
1080p, 30 fps, 12 min 14 s, -14.4 LUFS, -1.2 dBTP. `studio/NYOS/final/` (two parts, see README there). Title/credits: `studio/NYOS/DESCRIPTION.md`, thumbnail `thumbs/thumb-c.jpg`. Not posted, not scheduled. Audio not yet approved by ear (MUSIC_RULES).

## Lake Nyos YouTube draft (1 Jan 2027)
Nishant said "schedule it". Draft made, NOT yet scheduled (waiting for yes on the date): YouTube, public, 17 Jan 2027 15:00 Berlin, thumbnail C.
postId 8ce000f0-7fd6-411d-879d-992fdf11b4ac, publicationId af6e3f29-5f59-4e02-81db-285c9c2995e4, revision a8eb13c6.

Update 1 Jan: sent to YouTube with 3 Jan 15:00, but 3 Jan already has the Wow! Signal (08:00). Must move to Sunday 10 Jan 08:00 Berlin once the upload finishes (see studio/LONG_VIDEOS.md).

Update 1 Jan 11:00: first upload (YT 9IYBkaqqntY) is private with no publish time. New draft for 10 Jan 08:00 Berlin (publicationId 82d2f4c8, revision 6acc2d04) waits for the upload limit to reset on 2 Jan 09:00 Berlin; reminder set 09:12.

Update 2 Jan: upload for 10 Jan 08:00 Berlin started (publicationId 82d2f4c8), not confirmed yet.

DONE 2 Jan: Lake Nyos uploaded for Sunday 10 Jan 08:00 Berlin, YT m978ROB530o. Old private copy 9IYBkaqqntY to be deleted by Nishant. Nothing else pending for this video.
