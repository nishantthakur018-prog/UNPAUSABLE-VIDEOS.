# Camera direction
Always first person. The face is never shown and there is no mirror. Small seeded hand-held movement; exact key frames are in `src/scenes/scene_0X_*.js` (`rig.keys`: time, position in metres, look-at, lens, tilt, easing).

| Time | Move | Easing |
|---|---|---|
| 0 - 7.3 | leaning back in the chair, then slowly toward the laptop, last push into the screen | power3.out, power4.inOut |
| 7.3 - 20.9 | tiny leans closer as the answers get harder | sine.inOut |
| 20.9 - 21.75 | dive through the screen, lens widens 50 to 64 degrees | expo.in |
| 21.75 - 30 | abstract space: fly-in, through 365, around the month ring, slow drift to the single point | expo.out / expo.in / sine |
| 30 - 38.1 | back at the desk, almost still, then travels into the words "one thing" | sine.inOut |
| 39.9 - 49.5 | looks down right to the notebook, leans in with the pen, dives into the blank line | power2.inOut, expo.in |
| 49.5 - 54 | low over the road of twelve points, rises on the hit at 52 | expo.out |
| 54 - 57.4 | lid closes; look at the clock 05:59 > 06:00 | sine.inOut |
| 57.4 - 62 | lean forward, stand up, turn, five steps, handle | power2.in, power3.inOut |
| 62 - 75 | through the door, walk toward the sunrise, slow stop | power2.inOut, sine.out |
