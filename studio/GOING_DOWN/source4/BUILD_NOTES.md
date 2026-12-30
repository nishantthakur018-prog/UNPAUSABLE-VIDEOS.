# Going Down Part 4 build notes (autopilot, 26 Dec)
- Scene = source3/p3.py car (copied into p4.py) + p4_world.py (Part 2 rock helpers: mantle olivine and basalt walls; the
  upside-down sea floor with stalks, marine snow drifting up, bubbles sinking) + p4_time.py (timeline, lights, camera).
- Render: `SPP=12 RES=540x960 python p4.py <frames> 0:672` (bpy 5.3.1 from pip; ~12 s/frame on 2 cores, ~2.3 h). Skips frames on disk.
- Post: `python post4.py <frames> <out> 0 1`, then
  `ffmpeg -framerate 24 -i out/f%04d.jpg -i p4.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -af volume=1.3,alimiter=limit=0.6:level=0 -c:a aac -b:a 192k -shortest PART_4_THE_OTHER_SIDE.mp4`
- Audio: `python audio_p4.py` -> p4.wav (28 s).
- Last frame = Part 1 frame 0 camera: p (.44,-.50,1.33), target (.625,0,1.30), lens 26, DOF f/1.6; cover back over the hidden button.
