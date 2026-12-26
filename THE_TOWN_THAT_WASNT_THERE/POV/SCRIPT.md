# EPISODE 1: THE ARRIVAL, through Daniel's eyes

Fiction. The whole film is what Daniel sees: his walk, his bag, his blinks, his breath. We never see his face.
The camera is never parked. No narrator. Only the five lines of the original script are spoken.

## Hook
| | Picture | Words |
|---|---|---|
| A (used) | From behind wet glass: a man alone under a lamp. One flicker and he is gone. | WATCH THE MAN |
| B | A clock flips to 3:17 and the whole room stops | 3:17 |
| C | A missing poster with your own name | THIS IS YOU |

Why A: it is the script's own opening, it moves from frame 0, and it gives the viewer a job, so the vanishing happens to them.
Main trigger: unfinished story.

## First 10 seconds
| Time | Picture |
|---|---|
| 0-1 | Moving to the window, the man is already there |
| 1-3 | "WATCH THE MAN", the lamp stutters, at 2.95 he is gone |
| 3-4 | Silence. A blink. |
| 4-7 | "7 MINUTES EARLIER". You walk in the rain, look down at your bag, look up at the diner |
| 7-10 | An old man in the doorway: "You shouldn't be here tonight." |

## Loop map
| # | Time | Beat | Answers | Opens |
|---|---|---|---|---|
| 1 | 0 | A man vanishes under a lamp | | Where did he go? |
| 2 | 4 | You arrive, 7 minutes earlier | when this is | who are you? |
| 3 | 7 | "You shouldn't be here tonight." | the town is afraid | of what? |
| 4 | 12 | "What happens tonight?" / "At 3:17… the siren sounds. Then someone is gone." | the rule | is it true? who? |
| 5 | 21 | 3:17. Everyone freezes, a spoon falls, the siren starts | it is true | who is next? |
| 6 | 25 | The same man, the same lamp, gone | the opening | where is he? |
| 7 | 31 | "Where did he go?" / "Who?" | nobody remembers him | did he exist? |
| 8 | 38 | The poster: his photo | he did exist | why this name? |
| 9 | 40 | The name is DANIEL | | is it me? (part 2) |

## Join
The last picture is the same lamp as the first one. It flickers out, black, TO BE CONTINUED, and the replay starts under that lamp.

## Added to the script
Two short on-screen cards ("WATCH THE MAN", "7 MINUTES EARLIER"), because there is no narrator to explain the cold open. Nothing else is added.

## Make it
`POV/src/lines.py` (voices, timeline) > `POV/src/film.py frames 0 1325 <folder>` > `POV/src/sound.py` > `POV/src/words.py <folder> out.mp4 0 45.4`
