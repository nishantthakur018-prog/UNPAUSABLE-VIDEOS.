#!/bin/bash
# captions + sound + video.  assemble.sh <scratch dir>
S="$1"; R="$(cd "$(dirname "$0")" && pwd)"; V=$S/real/vt/bin/python; . $S/town/env.sh
$PY "$R/overlay.py" $S/push/prev $S/push/times.json $S/push/over && $V "$R/sfx.py" $S/push/prev/cuts.json $S/push/take.wav $S/push/mix.wav &&
ffmpeg -v error -y -framerate 30 -i $S/push/over/%05d.jpg -i $S/push/mix.wav -c:v libx264 -crf 21 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 160k -shortest $S/push/pushup_preview.mp4 && echo ASSEMBLED
