# ITO 002 — How does a mechanical keyboard work? — Research notes

Model: generic keyboard + generic "MX-style" switch. No brand shape or logo.

## Switch parts (MX-style)
Keycap · stem (slider, cross-shaped top) · spring · upper housing · lower housing · two metal contact leaves · pins to the PCB.
The stem's leg holds the moving contact leaf away from the fixed leaf. Pressing the stem down moves the leg; the leaf springs
over and touches the other leaf → circuit closed. The spring pushes the stem back up.

## Numbers (standard full-size MX switches)
- Pre-travel (actuation) 2.0 mm, total travel 4.0 mm — Cherry MX2A Red/Black/Brown product pages.
- Clicky MX Blue actuates around 2.2 mm (spec range 1.6–2.8 mm) — Tom's Hardware spec article.
- Low-profile / speed switches differ (e.g. 1.0–1.2 mm actuation) → video says "~2 mm" and "generic".

## Three switch types
- Linear: smooth, no bump. Tactile: a bump around the actuation point. Clicky: bump + sharp click
  (in MX Blue-style switches a separate click jacket on the stem snaps down).

## Key matrix + diodes (general electronics, stable knowledge)
- Keys are wired in a grid of rows and columns so a chip needs ~rows+cols pins instead of one per key.
- The chip drives one column at a time and reads which rows are connected → finds the pressed key.
- With 3+ keys pressed, current can sneak through other keys and make a "ghost" key appear; a diode on each key
  only lets current flow one way, so this can't happen (enables n-key rollover).
- Chip sends a key code to the computer over USB (HID); the OS turns it into a character.

## Sources
- https://www.cherry.de/en-us/product/mx2a-red (2.0 mm pre-travel, 4.0 mm total)
- https://www.cherry.de/en-us/product/mx2a-brown (tactile, 2.0 / 4.0 mm)
- https://www.tomshardware.com/features/mechanical-switch-spec-ranges-and-those-pesky-plus-and-minus-signs (MX Blue 2.2 ± 0.6 mm)
- https://www.pcgamer.com/best-mechanical-switches-for-gaming (parts list, linear/tactile/clicky definitions)
