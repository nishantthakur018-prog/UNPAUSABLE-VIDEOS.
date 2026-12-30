# WHAT IF YOU NEVER CUT YOUR HAIR? — production plan (stage 3 of 8, nothing built yet)

~55 s, 1080x1920, 30 fps. Times are estimates; the recorded voice sets the real ones at the animatic.

## 1. What the two references do
- A (@zackdfilms, 54 s): one object is passed through the whole story, so scenes feel linked. A new picture for almost every phrase. 1-3 word captions. Constant sound bed, -14 LUFS.
- B (@its.built.different, 84 s): one hero object, cut open, shows exactly what is said. Problem > mechanism > payoff. Short white flashes mark chapters. -14 LUFS.
- We borrow: ONE hero (a single amber hair strand) in every shot, one picture per phrase, cutaways that match the words.
- Checked by eye and level meters only. Music and effects were not listened to or identified.

## 2. Hook (BRAINQUAKE hook rules)
| | Picture | Line |
|---|---|---|
| A (chosen) | Room drowning in hair, only the friend's eyes show, hair still pouring | "Never cut your hair. Is this you?" |
| B | Friend trips over a five-metre braid | "Five metres of hair. Real." |
| C | Macro: a follicle switches off | "Something on your head just quit." |

A: strongest picture, about "you", answered honestly by 4 s. Main trigger: curiosity gap (it would NOT happen, why?).

0-1 s hair pouring, eyes blink. 1-3 s question. 3-6 s "Nope." hair freezes and drops away to normal long hair. 6-10 s "Something up there keeps hitting stop."

## 3. Narration (voice: Qwen3-TTS, directed per line)
| # | Line | Acting |
|---|---|---|
| 1 | Never cut your hair. Is this you? | big, amused |
| 2 | Nope. Your hair quits way before that. | flat, deadpan, pause after "Nope" |
| 3 | Something up there keeps hitting stop. | low, teasing |
| 4 | Meet the follicle. A tiny factory under your skin. | warm, wonder |
| 5 | Cells at the bottom multiply, harden, and get pushed up. About a centimetre a month. | rhythmic |
| 6 | The hair you can see? It isn't even alive. | whisper, surprise |
| 7 | Then one day, the factory shuts down. On purpose. | suspense, long pause |
| 8 | First it grows, usually for two to six years. That's anagen. | clear |
| 9 | Catagen: a few weeks of packing up. Telogen: about three months of rest. Then the old hair falls out. | lighter |
| 10 | Fifty to a hundred a day. But every follicle has its own clock, so you never go bald all at once. | comic relief |
| 11 | A longer growth phase means longer hair. Your genes mostly set that timer. | confident |
| 12 | So cutting it makes it grow faster, right? | mock certainty |
| 13 | Snip. The factory didn't even notice. | punchline |
| 14 | And the tips are the oldest part. Years of sun and brushing, so many snap first. | softer |
| 15 | Yet one woman's hair measured over five and a half metres. | awe |
| 16 | Send this to a "trims make it grow" friend. So go on, promise you'll... | cheeky, runs into line 1 |

### Facts and sources
- About 1 cm a month; anagen years, catagen about 2-3 weeks, telogen about 3 months; most follicles in anagen: NCBI StatPearls (ncbi.nlm.nih.gov/books/NBK499948, NBK513312). Ranges differ (2-6, 2-7, 2-8 years), so we say "usually two to six".
- 50-100 hairs a day, genes and growth phase: American Academy of Dermatology. Page still to be opened and linked before the animatic.
- Cutting does not change growth: scientificamerican.com (shaving/thickness); a dermatology source to be added before the animatic.
- Weathering at tips: split ends studies, library.scconline.org.
- Record 5.627 m, Xie Qiuping, measured 2004: guinnessworldrecords.com/world-records/longest-hair-female.

## 4. Loop map
| # | Answers | Opens |
|---|---|---|
| 1 | - | Would that be me? |
| 2 | No | Why not? |
| 3 | Something stops it | What? |
| 4-5 | A follicle builds hair | Why would a factory stop? |
| 6 | Visible hair is dead | So what decides? |
| 7 | It shuts down | For how long, why? |
| 8-9 | Three phases | Why am I not bald? |
| 10 | Separate clocks | Why do some get longer hair? |
| 11 | Longer anagen | Can scissors change it? |
| 12-13 | No | Then why does long hair look thin? |
| 14 | Old tips break | How long can it get? |
| 15 | 5.6 m, rare | Who needs to hear this? |
| 16 | Share | "promise you'll..." > line 1 |

## 5. Shot sheet
Camera notation: position > position (metres, Z up, subject at origin, friend's eyes at z 1.55), "look" = aim point (rotation comes from it), lens, ease. Starting values, tuned in the animatic. Frames = seconds x 30.

| Shot, time | Line | On screen and animation | Camera (keys) | Transition out | SFX (s) / music | Caption | Why |
|---|---|---|---|---|---|---|---|
| S1 0.0-3.0 | 1 | Room fills with hair strands; friend's eyes peek, blink twice; amber strand in front | f0 (0,-0.55,1.58) > f90 (0,-1.9,1.65); look eyes; 35>28 mm; ease-out; f/2.8 | hair freezes | 0.0 hair rush 1.5s; 1.4 two cartoon blinks / M1 starts | NEVER CUT YOUR HAIR? | premise |
| S2 3.0-6.0 | 2 | On "Nope" all hair stops, drops; friend left with waist-length hair, blows a lock from face | hold 0.4s on f90 frame; then push f102>f180 to (0,-1.35,1.55), 45 mm | amber strand swings across lens | 3.0 record stop 0.3s; 3.4 soft thud; 5.1 puff / M1 cuts, 0.4s silence | NOPE. | payoff 1 |
| S3 6.0-9.0 | 3 | Red-amber STOP button graphic on the scalp; strand's growth counter halts | top-down (0,-0.15,2.45)>(0,-0.05,2.05), look crown, 50>65 mm, ease-in | dive into the scalp along the strand | 6.9 mechanical click; 8.5 whoosh 0.6s / M2 low pulse | SOMETHING HITS STOP | opens mystery |
| S4 9.0-13.0 | 4 | Skin cross-section, follicle and shaft labelled, bulb glowing | macro start at strand surface (0,-0.12,0.10), pull to (0,-0.55,0.02) f390, look mid-follicle, 80 mm, f/4 | camera slides down the shaft | 9.0 soft fizz; 10.2 reveal chime / M2 adds marimba | FOLLICLE | name the parts |
| S5 13.0-18.5 | 5 | Cells divide at bulb, turn solid, push strand up; ruler counts 1 cm, calendar flips one month | side tracking (0.35,-0.4,-0.08)>(0.35,-0.4,0.14), look strand, 90 mm, linear-ish for the conveyor | follow strand up past skin | each division: tiny pop; 16.8 ruler tick x4; 18.0 page flip | ~1 CM A MONTH | shows growth |
| S6 18.5-21.5 | 6 | Above skin the strand goes matte, label NOT ALIVE; friend pokes it, shrugs | continue rise to (0.1,-0.7,0.45), look strand above skin, 65 mm | match cut: strand bends into a circle | 19.4 hollow tap; 20.6 cartoon shrug | NOT ALIVE | surprise |
| S7 21.5-25.5 | 7 (rehook 1) | Back in the bulb; light goes out room by room, follicle shrinks slightly | slow push (0,-0.6,0)>(0,-0.32,-0.04) f765, 85 mm, ease-in | circle strand becomes the cycle ring | 22.0 music stops; 23.6 power-down 0.9s; 1s silence | ON PURPOSE. | rehook |
| S8 25.5-30.5 | 8 | Cycle ring; anagen arc fills cyan, years 1-6 tick; small follicle in the middle grows | flat front (0,-3,0), 70 mm, 5% push only | ring rotates to next arc | 25.5 ring whoosh; ticks each year / M3 focused | ANAGEN · USUALLY 2-6 YEARS | stage 1 |
| S9 30.5-37.0 | 9 | Violet catagen arc: follicle shrinks. Grey telogen arc: rest; old hair slides out | same ring; ring turns 120 deg twice, ease in-out | falling hair leaves the ring | 30.8 soft creak; 33.2 sleepy tone; 36.0 pluck | CATAGEN / TELOGEN | stages 2-3 |
| S10 37.0-43.0 | 10 | The hair lands among a few others (50-100 counter); pull back: thousands of follicles, each a different colour phase, blinking out of step | follow hair down, then rise to (0,-1.2,2.6), look crown, 35 mm | two follicles stretch into two strands | 37.6 feather landing; counter clicks; 41.0 twinkle | OWN CLOCK | not bald |
| S11 43.0-46.5 | 11 | Two strands side by side, short timer vs long timer; longer one passes shoulder | front (0,-2.2,1.2), rack focus short>long at 44.6, 50 mm | scissors swing in from right | 43.5 two timers winding / M3 | LONGER PHASE = LONGER HAIR | explains difference |
| S12 46.5-51.0 | 12-13 (rehook 2) | Giant scissors snip the tip; split screen line: bulb below keeps same pace, speed meter unmoved | f1395 at blades (0.25,-0.5,1.0) 70 mm; on snip whip down the strand to the bulb in 8 frames, motion blur | tip falls, becomes S13 tip | 46.8 blade open; 47.6 SNIP; 47.9 whip; 49.0 flat buzzer / M4 hit on snip | SNIP. NOTHING CHANGED | myth |
| S13 51.0-54.5 | 14 | Extreme macro of old tip: cuticle scales lifting, split, one snaps | orbit 25 deg around tip, radius 0.06, 100 mm, f/2.8 | snapped piece flies into S14 | 51.3 brush scrape; 53.4 dry snap / M5 calm | OLDEST = TIPS | breakage |
| S14 54.5-58.0 | 15 | Strand unrolls past a 5.6 m measuring tape beside a two-storey silhouette, friend looks up | crane (0,-4,0.6)>(0,-7,3.2), look tape top, 28>24 mm, ease-out | tape coils back into the friend's head | 54.5 tape zip; 56.8 gasp + shimmer | 5.627 M · RECORD | awe |
| S15 58.0-62.0 | 16 | Friend raises hand to promise; hair starts pouring again, room fills, ends on the exact S1 frame 0 | (0,-1.35,1.55) > (0,-0.55,1.58), 45>35 mm, ends on S1 f0 | LOOP | 59.0 hair rush rises, cut on the S1 rush | SEND THIS TO... | loop |

Length came out at ~62 s; if the voice runs long, trim lines 11 and 14 first.

VFX: hair = curve strands with instancing (no physics sim); cuticle scales = instanced plates; labels and ring = 2D overlay in titles.py style. The follicle cutaway is labelled "simplified".

## 6. Music (M1 and M2 checked on incompetech.com, not yet listened to or downloaded)
| Cue | Where | Mood | Candidate to check |
|---|---|---|---|
| M1 | 0-3 s | playful, instant | Kevin MacLeod, "Sneaky Snitch" (incompetech.com) |
| M2 | 6-22 s | light curious science | Kevin MacLeod, "Investigations" |
| M3 | 25.5-46 s | focused | pick on scottbuckley.com.au or freepd.com |
| M4 | 46.5-51 s | one sharp accent | our own sting, made in code |
| M5 | 51-62 s | calm, then friendly | pick on scottbuckley.com.au or freepd.com |

Checked 30 Dec:
- "Sneaky Snitch", Kevin MacLeod, 2:17, 87 bpm, oboe/strings/snare, "bouncy, humorous, mysterious". https://incompetech.com/music/royalty-free/music.html
- "Investigations", Kevin MacLeod, 1:34, 94 bpm, pizzicato/marimba/glockenspiel, "humorous, mysterious". Same site.
- Licence: Creative Commons By Attribution 4.0 (https://incompetech.com/music/royalty-free/licenses/). Credit for the post text: "Sneaky Snitch" and "Investigations" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0, http://creativecommons.org/licenses/by/4.0/
- Pixabay refuses automated access, so it is not used unless Nishant downloads a track by hand.

Before use, each other track gets: title, artist, page link, licence, credit line. Credit goes in the post text. If none can be verified, we say so and make our own music in code.
SFX: cartoon, mechanical and whoosh sounds made in code (no licence needed); organic ones (snip, brush, paper, snap) from CC0 files on freesound.org, each listed with its link. Levels: effects 8-14 dB under the voice, music 16-20 dB under, fades 30 ms (effects) and 0.5 s (music). Final -14 LUFS, under -1 dBTP.

## 7. Reuse and missing
- Reuse: friend + room (friend.py), captions (titles.py), mix code (sound.py), fonts, render scripts, colours.
- Build: long-hair system, skin/follicle cutaway, cycle ring, scissors, measuring tape, strand macro.
- No downloadable guide exists, so none is promoted.

## 8. Risks
1. No graphics card here, and the PC does not accept cloud sessions. Hair is slow to render: likely 8-14 hours for the final. Eevee needs a graphics card, so Cycles stays.
2. M3 and M5 are not chosen yet.
3. Thick hair filling a room (S1, S15) is the hardest shot; test it first.
4. I cannot hear audio; Nishant must listen to the preview.

## Stages
Next: animatic (grey models, scratch voice, real camera moves) > Nishant approves > build > audio > low-res preview > approve > final > schedule.
