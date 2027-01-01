#!/bin/bash
# build.sh PYTHON BLOODSHOT_CHECKOUT WORKDIR WIDTH HEIGHT SPP OUT.mp4   (run `bloodshot setup` once first)
set -euo pipefail
PY="$1"; B="$2"; S="$3"; R="$(cd "$(dirname "$0")" && pwd)"
"$PY" "$R/gen.py" "$B" >/dev/null
export BLOOD_CC="${BLOOD_CC:-$(command -v clang-19)}" BLOODSHOT_TRACE=cpu
(cd "$B" && ./scripts/bloodshot build rice >/dev/null 2>&1)
rm -rf "$S/raw" "$S/frames" "$S/titled"; mkdir -p "$S/raw" "$S/frames"
BLOODSHOT_SPP="$6" "$B/target/rice" --size "$4x$5" --scale 1 --stills "$S/raw" --at "$(seq -s, -f 'f%.0f' 0 239)" > "$S/render.log" 2>&1
for i in $(seq 0 239); do mv "$S/raw/f$i.png" "$S/frames/$(printf 'f%04d.png' $i)"; done
"$PY" "$R/../src/overlay.py" "$S/frames" "$S/titled"
"$PY" "$R/../src/sound.py" "$S/sfx.wav"
ffmpeg -y -v error -framerate 30 -i "$S/titled/f%04d.png" -i "$S/sfx.wav" -af loudnorm=I=-15:TP=-1.5 -ar 48000 \
  -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$7"
echo BUILT "$7"
