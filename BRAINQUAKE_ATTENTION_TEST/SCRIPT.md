# The Purple Visitor: attention test (24 s, loops)

Queue item: "Count the cyan balls" attention test with something odd walking through (AUTOPILOT.md build queue 3).
Own scene: glowing balls bouncing in a dark 3D room and a purple penguin. Not a copy of any known test video (no people, no gorilla, no basketball).

## Three hooks (picture + line)
1. CHOSEN: balls already bouncing on frame 1, big text "COUNT THE CYAN BOUNCES" and "Ignore the purple ones."
   The viewer gets a job before they can judge the video, and the job is what makes the trick work.
2. The purple penguin standing in the middle of the balls, "You will not see this penguin." Rejected: it gives the answer away and kills the test.
3. A freeze frame with "Only 1 in 2 people see it." Rejected: it tells people to look for something, so the test fails, and the number would be a stretch.

Main trigger: prove it now (a test on your own attention). Second: guess first (how many bounces?).

## 0-10 s, second by second
| Time | Picture | Line (spoken + on screen) |
|---|---|---|
| 0-1 | 7 balls already bouncing in the room (3 cyan, 4 purple), text already up | "COUNT THE CYAN BOUNCES" |
| 1-3 | first cyan floor hits get a small ring and a counter: 1, 2, 3 | VO "Count every time a cyan ball hits the floor." on screen "Ignore the purple ones." |
| 3-6 | counter goes 4, 5 on real cyan bounces (proof of how to count), then hides | VO "Ignore the purple ones. Now you keep counting." |
| 6-10 | counter gone, a time bar runs down, "KEEP COUNTING" | no voice, only bounce sounds (talking would break the test) |
The purple penguin walks in from the right at 7.6 s and is gone at 12.6 s.
Rule 6-10 s "bigger question": here the open question is "how many will I get?", and the hidden one is the penguin.

## Loop map
| # | line | answers | opens |
|---|---|---|---|
| 1 | COUNT THE CYAN BOUNCES (0 s) | - | can I do it? |
| 2 | Count every time a cyan ball hits the floor (counter 1-5) | how to count | will I keep up? |
| 3 | Now you keep counting (timer bar) | - | how many? |
| 4 | Stop. How many? (14 s) | - | am I right? |
| 5 | Fifteen. | the count | (immediately) "But did you see the penguin?" |
| 6 | Replay with a ring on the penguin | there was a penguin | how did I miss it? |
| 7 | In a famous 1999 study, half the people missed a gorilla | it is normal | why? |
| 8 | It was purple, like the balls you were told to ignore. Your brain filtered it out. | the biggest answer: why | did you see it? |
| 9 | Did you see it? Tell me. Then try it on a friend. -> back to frame 1 "COUNT THE CYAN BOUNCES" | - | (loop) |

Last frame joins the first: from 22.2 s the room is shown again with the balls at sim time -1.8 s, so at 24 s the picture is exactly frame 0, with the same text.

## Pre-build checklist
1. Every row but the last opens something: yes.  2. Frame 1: balls already bouncing, text already up.  3. On-screen question: "COUNT THE CYAN BOUNCES" (4 words).
4. Job: count. Held-back answer: the penguin and why it was missed, paid off 16-22 s.  5. Last frame = first frame.
6. Follow reason: "More tests on your brain: follow" in the last 2 s with the comment question.

## Facts and sources
- Simons and Chabris (1999), "Gorillas in our midst", Perception 28: about half of the people counting basketball passes did not notice a person in a gorilla suit (on screen about 9 s).
  https://www.apa.org/monitor/apr01/blindness
- Most, Simons, Scholl, Jimenez, Clifford and Chabris (2001), "How not to be seen", Psychological Science 12(1): people tracking black or white shapes
  were more likely to miss an unexpected object when it looked like the items they were told to ignore; nearly 30% even missed a bright red cross on screen for 5 s.
  https://www.psychologicalscience.org/journals/psychological-science/1467-9280.00303/  and  https://www.apa.org/monitor/apr01/blindness
- Ding, Hults, Raja and Simons (2023), Attention, Perception and Psychophysics 85(7): noticing changes with how similar the unexpected object is to the ignored shapes.
  https://experts.illinois.edu/en/publications/similarity-of-an-unexpected-object-to-the-attended-and-ignored-ob/
- The count (15 cyan floor bounces from 0 to 14 s) is computed from the animation code (src/sim.js), not guessed.
Honesty: the video never says "you missed it". It asks. "Your brain filtered it out" is said only after "if you missed it". Simplified, not a lab test.
