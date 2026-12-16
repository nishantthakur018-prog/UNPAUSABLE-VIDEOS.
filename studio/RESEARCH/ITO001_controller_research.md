# ITO 001 — How does a gaming controller work? — Research notes

Model in the video: **generic controller** (not Xbox, PlayStation or Nintendo). Layout is the common "dual-stick + ABXY + D-pad" layout. Say this on screen in the first shot.

## Main components (all real, all standard)
| Part | What it is | What it does |
|---|---|---|
| Top shell / faceplate | Plastic (ABS/PC) housing | Holds buttons in place |
| Face buttons (ABXY) + D-pad | Plastic caps | You press them |
| Rubber dome membrane | Silicone dome with a carbon (conductive) pill underneath | Springs the button back up; the carbon pill touches the board when pressed |
| Contact pads | Two interleaved copper "combs" on the PCB | Carbon pill bridges them → circuit closes → button = ON |
| PCB (circuit board) | Fibreglass board with copper traces | Connects everything |
| Microcontroller (MCU) | Small chip, the "brain" | Scans all buttons and sticks many hundreds of times per second, packs the result into a data packet (USB-HID report) |
| Analogue sticks | Stick on a 2-axis gimbal | Each tilt axis turns one **potentiometer** (variable resistor) → voltage → MCU's ADC turns it into a number (e.g. 0–255 or 0–1023) |
| Hall-effect sticks (newer/upgrade) | Magnet + magnetic sensor instead of potentiometer | No physical wear → no "stick drift" |
| Rumble motors | ERM (eccentric rotating mass) motors in the grips | Off-centre weight spins → whole controller shakes. Usually one heavy weight (low, deep rumble) + one light weight (fast, buzzy rumble) |
| Newer haptics | Voice-coil / linear actuators (e.g. PS5 DualSense, Switch "HD rumble") | Finer, more detailed vibration than ERM motors |
| Battery | Li-ion pack or AA cells | Power |
| USB port + wireless radio/antenna | USB-C/micro-USB, Bluetooth or 2.4 GHz | Sends the data packet to the console/PC |

## The full chain (what the video shows)
Press A → dome collapses → carbon pill bridges copper pads → MCU sees the pin change → packs "A = 1" into the next report → sent over USB or radio → console reacts. The controller side takes only a few milliseconds.

## Interesting facts (for captions / pinned comment)
- "Stick drift" = worn potentiometer tracks or dirt → MCU reads a tilt that isn't there. Hall-effect sticks fix this.
- The two rumble motors have **different weights** on purpose: big = low rumble, small = sharp buzz.
- Your buttons have no "click switch" inside — it's a rubber dome and a dot of carbon.
- Many wired controllers report to the PC up to 1000 times a second (1000 Hz polling) — varies by model. Video uses the safe wording "100s of times a second".

## Accuracy guard-rails
- Don't name a brand or show a brand's exact shape/logo.
- Don't claim one exact polling rate or latency for "all controllers".
- Triggers (analogue, own sensors) and bumpers (often tactile switches) were left out of Ep 001 → good follow-up episode.
- Battery: most rechargeable controllers use a Li-ion pack (~3.7 V nominal); some use AA cells; wired-only pads take USB power. The video says only "Li-ion battery feeds it all" and calls the model generic.
- Stick read-out 0–255 is an example scale (8-bit). Real controllers use 8–16-bit values.
