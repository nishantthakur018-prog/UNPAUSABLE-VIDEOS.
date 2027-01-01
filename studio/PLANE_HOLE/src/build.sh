#!/bin/bash
# build.sh PYTHON WORKDIR WIDTH SAMPLES OUT.mp4   (finished frames are kept; delete them after changing the scene)
set -euo pipefail
PY="$1"; S="$2"; R="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$S/frames"
"$PY" "$R/scene.py" "$S/frames" "$3" "$4" > "$S/render.log" 2>&1
"$PY" "$R/overlay.py" "$S/frames" "$S/titled"
"$PY" "$R/sound.py" "$S/sfx.wav"
ffmpeg -y -v error -framerate 30 -i "$S/titled/f%04d.png" -i "$S/sfx.wav" -af loudnorm=I=-15:TP=-1.5 -ar 48000 \
  -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$5"
echo BUILT "$5"
