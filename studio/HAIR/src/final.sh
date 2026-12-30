#!/bin/bash
# Full-quality hair video. Safe to run again: finished frames are skipped.  final.sh <scratch dir>
S="$1"; R="$(cd "$(dirname "$0")" && pwd)"; . $S/town/env.sh; export FPS=30
$PY "$R/real.py" $S/hair/full $S/hair/times_c.json 1080 16 seq 0 3000 >> $S/hair/full.log 2>&1 || exit 1
$PY "$R/overlay.py" $S/hair/full $S/hair/times_c.json $S/hair/fullov && $S/real/vt/bin/python "$R/sfx.py" $S/hair/full $S/hair/take_C.wav $S/hair/mix_c.wav && ffmpeg -v error -y -framerate 30 -pattern_type glob -i "$S/hair/fullov/*.jpg" -i $S/hair/mix_c.wav -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -af "loudnorm=I=-14:TP=-1.5" -ar 48000 -c:a aac -b:a 192k -shortest $S/hair/hair_FINAL.mp4 && echo FINAL DONE
