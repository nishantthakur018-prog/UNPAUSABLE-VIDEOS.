# ITO004 — TV remote (generic) — research notes (19 Dec 2026)

- Button: silicone rubber keypad; each key has a dome with a conductive carbon pill underneath. Pressing collapses the
  dome and the pill bridges two interleaved (comb-shaped) traces on the PCB -> circuit closes.
- The remote's chip (encoder IC) detects which key closed and turns it into a code (1s and 0s).
- An infrared LED at the front blinks that code out. Typical consumer IR LEDs ~940 nm (850–950 nm). Human vision ~380–700 nm.
- Each burst is chopped at a carrier, commonly 38 kHz (NEC), so the TV can ignore sunlight/lamps.
- NEC: 32 bits per message (address, inverted address, command, inverted command), ~67.5 ms per message.
- TV: IR receiver module (photodiode + filter tuned to the carrier) behind a dark window in the bezel decodes the bits.
- Phone cameras (esp. front cameras) often show the IR LED as a purple/white flash.

Sources:
- https://www.digikey.com/en/maker/tutorials/2021/understanding-the-basics-of-infrared-communications
- https://techdocs.altium.com/display/FPGA/NEC Infrared Transmission Protocol
- https://wikipedia.com/wiki/Consumer_IR
- https://learn.sparkfun.com/tutorials/ir-communication/getting-started
- https://en.wikipedia.org/wiki/Silicone_rubber_keypad
- https://engineerfix.com/how-do-rubber-buttons-work/
Generic model: no brand shape, no logos.
