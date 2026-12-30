#!/bin/bash
# Five 2.5 s moving tests, 30 fps, small. Safe to run again: finished frames are skipped.  clips.sh <scratch dir>
S="$1"; R="$(cd "$(dirname "$0")" && pwd)"; . $S/town/env.sh; mkdir -p $S/push/clips
CLIP=75 $PY "$R/heroes.py" $S/push/clips $S/bp3d 360 12 1,5,7,9,17 >> $S/push/clips.log 2>&1 || exit 1
for n in 1 5 7 9 17; do ffmpeg -v error -y -framerate 30 -i $S/push/clips/c${n}_%04d.png -c:v libx264 -crf 19 -pix_fmt yuv420p $S/push/clips/c$n.mp4; done
printf "file c1.mp4\nfile c5.mp4\nfile c7.mp4\nfile c9.mp4\nfile c17.mp4\n" > $S/push/clips/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $S/push/clips/list.txt -c copy $S/push/pushup_tests.mp4 && echo CLIPS DONE
