# Going Down Part 3 build notes (autopilot)
- Render: `SPP=12 RES=540x960 python p3.py <frames> 0:690` (bpy 5.3.1 from pip in a venv; ~17 s/frame on 2 cores, ~3.3 h).
  Skips frames already on disk, so it resumes. Frames are pushed to branch `autopilot/going-down-3-frames` (folder frames/).
- Post: `python post3.py <frames> <out> 0 1` (needs pillow, opencv, numpy; font p8.ttf), then
  `ffmpeg -framerate 24 -i out/f%04d.jpg -i p3.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -af alimiter=limit=0.6 -c:a aac -b:a 192k -shortest PART_3_THE_CORE.mp4`
- Audio: `python audio_p3.py` -> p3.wav (needs helpers_audio.py = the old pilots/audio3.py helpers).
- Look checks done 25 Dec on stills 0, 60, 150, 290, 400, 470, 540, 640 (outer core lava look, inner core crystal look,
  display -6371, floor objects floating, objects on the ceiling).
