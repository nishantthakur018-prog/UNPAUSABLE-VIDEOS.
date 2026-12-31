#!/bin/bash
# Full quality, safe to run again (finished frames are skipped).  final.sh <scratch dir>
S="$1"; R="$(cd "$(dirname "$0")" && pwd)"; . $S/town/env.sh; mkdir -p $S/push/full_v
$PY "$R/preview.py" $S/push/full_v $S/bp3d 1080 12 $S/push/times.json >> $S/push/full.log 2>&1 || exit 1
$PY "$R/overlay.py" $S/push/full_v $S/push/times.json $S/push/full_over || exit 1
ffmpeg -v error -y -framerate 30 -i $S/push/full_over/%05d.jpg -i $S/push/mix.wav -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -shortest $S/push/pushup_FINAL.mp4 && echo FINAL DONE
