#!/bin/bash
# build.sh <empty temp folder>: renders all 720 frames, joins picture and sound, makes the preview
set -e; cd "$(dirname "$0")/.."; F=$1; mkdir -p "$F"
for i in 0 1 2 3; do node tools/render.mjs video $i 4 "$F" & done; wait
N=output/final/BRAINQUAKE_WHICH_LINE_IS_LONGER.mp4
ffmpeg -v error -y -framerate 30 -i "$F/%04d.png" -i audio/mix.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:a aac -b:a 256k -ar 48000 -t 24 -movflags +faststart $N
ffmpeg -v error -y -i $N -vf scale=540:-2 -crf 24 -c:a aac -b:a 128k -movflags +faststart output/preview/PREVIEW_540p.mp4
