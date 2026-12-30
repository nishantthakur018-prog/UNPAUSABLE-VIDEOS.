# Which Line Is Longer? (brain test, 24 s, loops)

Queue item: "Which line is longer?" built live in 3D, then rotated to show the trick (AUTOPILOT.md build queue 3).
Own scene: two glowing lines with fins (the Müller-Lyer figure, 1889, public domain idea) floating in a dark 3D space.
Built in code (three.js + canvas), BRAINQUAKE colours. No people, brands or logos.

## Three hooks (picture + line)
1. CHOSEN: the two lines already turning slowly in 3D, labels A and B, big text "WHICH LINE IS LONGER?".
   Guess first: the viewer has to pick before they can judge the video. The picture IS the question, so it works with the sound off.
2. A ruler laid over two equal lines, "Your brain is lying about this line." Rejected: the ruler gives away the answer in second 1.
3. The walls of a room already built around the lines, "Room corners trick your eyes." Rejected: the strangest part (the why) would be spent at once,
   and a room corner is not strange on frame 1.

Main trigger: guess first (pick A or B). Second: contradiction (you KNOW they are equal and still see B longer).

## 0-10 s, second by second
| Time | Picture | Line (spoken + on screen) |
|---|---|---|
| 0-1 | Two vertical cyan lines with fins, slowly swaying in 3D; labels A and B | on screen "WHICH LINE IS LONGER?" |
| 1-3 | Same, a small "A or B? Pick one." appears | VO "Which line is longer? A or B? Pick one." |
| 3-6 | Fins fly off, the bare lines slide side by side, amber ticks at top and bottom | VO "They're the same length. Exactly." on screen "SAME LENGTH" |
| 6-10 | Fins snap back, B looks longer again | VO "But B still looks longer. Even now that you know. Why?" on screen "YOU KNOW. YOUR BRAIN DOESN'T CARE." then "WHY?" |
6-10 s "bigger question": why your brain keeps the lie even after you know.

## Loop map
| # | line | answers | opens |
|---|---|---|---|
| 1 | WHICH LINE IS LONGER? (0 s) | - | which one? |
| 2 | A or B? Pick one. | - | was I right? |
| 3 | They're the same length. Exactly. | the answer to the pick | then why did B look longer? |
| 4 | But B still looks longer, even now that you know. Why? | B still looks longer | why does my brain keep doing it? |
| 5 | Your brain knows these shapes. (10.3 s, camera turns) | it's a known shape | where? |
| 6 | A is the corner of a building. Close to you. (walls grow) | where shape A comes from | and B? |
| 7 | B is the corner of a room. Far away. | where shape B comes from | why does far matter? |
| 8 | Far things look small, so your brain stretches them. (17.2 s, ghost of B grows) | the biggest answer: why B looks longer | is that proven? |
| 9 | On screen THAT'S THE FAMOUS IDEA, VO: Scientists still argue about it. (20 s) | honesty: it is the main theory, not settled | did I pick B? |
| 10 | Did you pick B? Tell me. (22.1 s) -> back to frame 1 "WHICH LINE IS LONGER?" | - | (loop) |

Last frame joins the first: from 22.3 s the walls fade out and the camera returns to the start pose; the sway is a function of
t that repeats every 24 s, so frame 720 (24.0 s) = frame 0 with the same text.

## Pre-build checklist
1. Every row but the last opens something: yes.  2. Frame 1: the two finned lines, already swaying, labels A/B, question up.
3. On-screen question: "WHICH LINE IS LONGER?" (4 words).  4. Job: pick A or B (paid off at 3-6 s); the held-back answer (why) is paid off at 17-21 s.
5. Last frame = first frame.  6. Follow reason: "Follow for more brain tests" in the last 2 s with the comment question.

## Facts and sources
- The figure is Franz Müller-Lyer's (1889). The line with arrowheads pointing out (A) looks shorter than the one with the tails (B), though both are equal.
  Scientific American Mind, "Illusions: The Quirks of Constancy": https://www.scientificamerican.com/article/the-quirks-of-constancy/
- The corner explanation (inappropriate constancy scaling): R. L. Gregory (1963), "Distortion of visual space as inappropriate constancy scaling",
  Nature 199, 678-680. https://www.nature.com/articles/199678a0.pdf . A looks like the outside corner of a building (near), B like the inside corner of a
  room (far); the brain scales far things up, so B looks longer.
- It is disputed: B. Rogers (2022), "When is an illusion not an illusion?", Frontiers in Human Neuroscience: "we have yet to find a satisfactory
  explanation of either the Müller-Lyer illusion or the Moon illusion." https://pmc.ncbi.nlm.nih.gov/articles/PMC9470761
- The two lines in the video are drawn exactly the same length in the code (same constant HL in src/film.js).
Honesty: the video says "That's the famous idea" and "Scientists still argue about it." It never says the corner theory is proven.

## Still check (sound off)
Stills at 0, 1, 3, 6, 10 s: frame 0 already shows the job (pick A or B) with the lines swaying; 3 s the answer is coming (fins fly off);
6 s SAME LENGTH with dashed rulers; 10 s WHY? A stranger has a job in second 1 and an open question at every check. First fix after stills:
figures were too wide and the camera turn too strong (B left the screen), so lines moved closer, walls shortened, turn 23 degrees.
