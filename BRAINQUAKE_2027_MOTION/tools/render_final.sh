#!/bin/bash
# HyperFrames render in 3 slices (finished slices are kept), then joined with the full mix.
cd "$(dirname "$0")/.."; P=output/parts; mkdir -p $P output/final
for s in 0 14 28; do f=$P/p$(printf %02d $s).mp4
 [ -s $f ] || { npx hyperframes render . -f 60 --start $s --end $((s+14)) --crf 15 -w 4 -o $P/tmp.mp4 --quiet > $P/$s.log 2>&1 && mv $P/tmp.mp4 $f || { echo "slice $s failed"; tail -5 $P/$s.log; exit 1; }; }; echo "slice $s done $(date +%T)"; done
for s in 00 14 28; do echo "file 'p$s.mp4'"; done > $P/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -i assets/audio/final_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 42 -movflags +faststart output/final/GIVE_ME_2026_BACK.mp4 && echo joined
