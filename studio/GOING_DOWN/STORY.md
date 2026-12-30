# GOING DOWN (four-part story)

An elevator is called from the bottom of the ocean, where nobody lives.

| Part | Place | Opening hook | Closing hook |
|---|---|---|---|
| 1 The Ocean | 0 to -10,935 m | Someone called this elevator from the bottom of the ocean | A hidden button lights up: -6,371 km |
| 2 The Rock | crust and mantle | It is going deeper than any human has ever dug | The knocking is now inside the wall |
| 3 The Core | centre of the Earth | You weigh nothing here | The display starts counting UP |
| 4 The Other Side | back to the surface | The doors finally open | We see who pressed the button |

Rules: every part must work alone, opens with a question and ends on a new one.

Part 1 facts checked: scuba record 332.35 m (Guinness), sunlight limit about 1,000 m (NOAA),
Titanic about 3,800 m (NOAA), Challenger Deep about 10,935 m and over 1,000 times surface pressure.
6,371 km is Earth's mean radius (general knowledge, not looked up).

Rendered in Blender 5.3 (Cycles): `python p1.py <frames dir> 0:640`, then `post.py`, then `audio.py`.

## Part 2 facts
Deepest hole ever dug: Kola borehole, 12,262 m, 23 cm wide (Wikipedia, Scientific American).
Diamonds form from about 150 km down (GIA, Harte 2010). The mantle is almost entirely solid; upper mantle rock
(peridotite) is green from olivine (Smithsonian, Wikipedia). The core begins at about 2,890 km (EBSCO, Wikipedia).
Ending: the elevator stops at the edge of the core and a hand pushes out through the steel wall from inside.
Rendered with `p2.py`, `post2.py`, `audio2.py`.

## Part 3 facts (checked 25 Dec 2026)
- The core begins about 2,890-2,900 km down; the outer core is mostly liquid iron and nickel, 4,500 to 5,500 °C
  (National Geographic Education, "Core": https://education.nationalgeographic.org/resource/core/).
- Inner core: solid, mostly iron, radius about 1,220 km (so it starts about 6,371 - 1,220 = 5,151 km down), about 5,200 °C,
  pressure nearly 3.6 million atmospheres; the boundary is about 6,000 °C, "as hot as the surface of the sun" (same source).
- At the centre the net pull of gravity is zero, because the Earth pulls equally from every side
  (University of Illinois Physics Van, "Is there a net gravitational force at the center of the Earth?":
  https://van.physics.illinois.edu/ask/listing/246858).
- Story logic (fiction): the car stops at the centre, things float, then it moves on past the centre. Now the centre is
  behind/above the floor, so gravity points at the ceiling and everything falls UP; the depth display counts back up
  although the car never turned around. Part 4 = The Other Side.
- The elevator, the liquid seen through glass and the crystals are a fictional 3D illustration; nobody can go there.
Rendered with `source3/p3.py` (Blender 5.3 via pip bpy), `post3.py`, `audio_p3.py` (helpers_audio.py). 690 frames, 24 fps, 28.75 s.

## Part 4 plan (written 25 Dec evening, with the new build rules: viewer job, frame-1 question, loop)
Not built yet. Start from source3/p3.py (same car, hand dent, display). Length is free: as long as every beat opens a new question (write the loop map first).
- Frame 1 (0-2 s): doors already open a crack, light pouring in, display racing up toward 0 km. On screen: "WHO PRESSED THE BUTTON?"
- 2-4 s, the job: "Guess before the doors open. Comment it." (small caption, stays up 2 s).
- 4-20 s: rising back through core, mantle and crust in fast beats (new thing every 2-3 s): orange glow -> green mantle rock ->
  dark crust -> the knocking from Part 2 again, now from OUTSIDE the doors. Display counts up to 0.
- 20-26 s: doors open on the same ocean-floor lobby as Part 1's first shot (the reveal of who pressed it lives here: decide the
  reveal in the script with the pre-build checklist; keep it fiction and no real people).
- 26-28 s: the call button lights up again by itself -> last frame = Part 1's first frame (loop the whole series).
  Last 2 s text: "GOING DOWN. Start from Part 1." plus the next series name once chosen.
Facts: re-use Part 2/3 sources (crust, mantle, core depths). Description says it is fiction based on research.
