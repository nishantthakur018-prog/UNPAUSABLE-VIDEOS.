# Learnings log (newest at the bottom)

## 2026-12-17 — baseline before any posts
- ITO001 (controller, 90 s, 24 fps) is the reference build.
- Known weak spots to watch in analytics: headline text was sometimes small on long lines (fixed: big font up to 29 chars);
  label anchors can drift (check every label in stills); battery was hidden in the shell (keep parts out in the open).
- Hypotheses to test: hook as a question vs. a bold claim; 75 s vs. 90 s; stick read-out style "data HUD" boosts watch time.

## 2026-12-17 — build notes from ITO002 (keyboard)
- BUG FIXED: box() bakes its location into the mesh, so label anchors must use the world bbox centre (ito_core.export_labels now does).
- Translucent macro shots render ~3x slower (~3 s/frame); keep them short. ITO002 (2250 frames @30 fps) took ~75 min.
- Audio peak after AAC can overshoot: normalise mixes to 0.79 (≈ -2 dBFS) so the MP4 stays ≤ -1 dB.
- Keyboard ran 75 s (shorter than ITO001's 90 s) — compare retention once both have data.
