#!/bin/bash
# Full-quality render: HyperFrames slices (skips finished ones), joined without re-encoding, with the full mix.
cd "$(dirname "$0")/.."; P=output/previews/parts; mkdir -p $P output/final
for s in 0 15 30 45 60; do f=$P/p$(printf %02d $s).mp4
 [ -s $f ] || { npx hyperframes render . -f 30 --start $s --end $((s+15)) --crf 17 --max-bitrate 11M -w 4 -o $P/tmp.mp4 --quiet > $P/$s.log 2>&1 && mv $P/tmp.mp4 $f || { echo "slice $s failed"; exit 1; }; }; echo "slice $s done $(date +%T)"; done
for s in 00 15 30 45 60; do echo "file 'p$s.mp4'"; done > $P/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -i assets/audio/final_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 75 -movflags +faststart output/final/BRAINQUAKE_THE_LAST_CONVERSATION_OF_2026.mp4 && echo joined
