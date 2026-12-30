# WHAT IF #1: THE SUN DISAPPEARED (about 35 s, 9:16)

## Hooks
| | Picture | Line |
|---|---|---|
| A (used) | Huge boiling Sun over Earth. It switches off. Earth stays sunny. | The Sun just disappeared. You don't know it yet. |
| B | A black hole grows in the middle of the Sun | The Sun is going out. From the middle. |
| C | Frozen sea under stars | This is your beach, one year without the Sun. |

Why A: the picture contradicts itself in one second (no Sun, still day). Main trigger: contradiction, with "you".

## 0-10 s
| Time | Picture |
|---|---|
| 0-1 | The Sun fills the top of the screen, moving. At 1.0 it is gone. |
| 1-3 | Earth is still bright under black space. "You don't know it yet." |
| 3-6 | The last light on its way to Earth: 8 minutes 20 seconds (proof) |
| 6-10 | "And when it ends, it starts in the middle." The hole opens |

## Loop map
| # | Voice | Answers | Opens |
|---|---|---|---|
| 1 | The Sun just disappeared. | | what happens to us? |
| 2 | But you don't know it yet. | nothing, for now | why not? |
| 3 | Its last light needs eight minutes to reach you. | the delay | what do I see then? |
| 4 | Then a hole opens in the middle of the Sun. | how it looks | why the middle? |
| 5 | The edge is farther away, so its light arrives last. Two seconds later, it's night. | the middle | and Earth? |
| 6 | Nothing holds Earth now. It flies off at thirty kilometres a second. | gravity is gone too | do we freeze? |
| 7 | In about a week, most of the world is below freezing. In a year, minus seventy. | how cold | is everything dead? |
| 8 | The sea turns to ice. But only on top. | not everything | what is down there? |
| 9 | Deep below, hot vents keep the water warm. Some life there never needed sunlight. | who survives | and right now? |
| 10 | So, is the Sun still there? The light you see is eight minutes old... | | (starts again) |

Join: the last picture is the bright Sun over Earth, the same as frame 0. Next line is "The Sun just disappeared."
Comment: "What would you do in your last 8 minutes of daylight?" Follow: next What If (Earth stops for one second).

## Facts
- Light and gravity need about 8 min 20 s from the Sun: NRAO https://public.nrao.edu/?p=32404 , EarthSky https://earthsky.org/space/sun-light-motion-change/ (also: Earth moves at about 30 km/s)
- Within days to a week the surface falls below freezing and the oceans start to freeze over; in about a year below 200 K (about -73 C): Caltech https://experts.caltech.edu/news/caltech-question-month-if-sun-ceased-exist-right-now-how-long-would-mankind-survive-would
- Ice insulates the water below, volcanic places in the deep sea stay liquid longest: Live Science https://www.livescience.com/planet-earth/what-would-happen-to-earth-if-the-sun-suddenly-vanished . Sources disagree on how long (1,000 years to far longer), so the video gives no number.
- The hole in the middle is our own calculation: the edge of the Sun is one solar radius (696,000 km) farther from us than the middle; divided by the speed of light = 2.3 s. It assumes the whole Sun vanishes at the same moment.
- STILL TO CHECK before the voice is recorded: "never needed the Sun" is true for some vent microbes, but many vent animals use oxygen made by plants. Say "some life", or name the microbes.
- The Sun cannot really vanish. Sizes and distance in the pictures are not to scale: say so in the caption.

## Make the pictures
`src/maps.py <cache>` once, then `src/space.py <cache> out.png <second>`. Earth maps: `studio/WOW_SIGNAL/assets/tex`.
