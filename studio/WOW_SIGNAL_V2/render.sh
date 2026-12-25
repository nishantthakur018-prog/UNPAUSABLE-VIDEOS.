#!/bin/bash
# render.sh <shots dir>: every shot, then the rewind (it plays the opening backwards, so it needs the finished opening first)
set -e; cd "$(dirname "$0")"; o=$1; mkdir -p "$o" assets/rewind
all=$(node render.mjs ids); main=$(echo "$all" | tr , '\n' | grep -v -x -e rewind -e ohio | paste -sd,)
node render.mjs video "$o" 4 "$main"
n=0; for s in slam:.6 slam:1.0 man:.7 man:1.2 stops:.3 stops:1.2 six:.5 six:1.2 grabs:.8 grabs:1.8 wow:.7 wow:1.6 y1977:1.0 y1977:1.8 s72:.8 s72:1.8 s72:2.4 never:.9 never:1.7 never:2.2; do ffmpeg -y -v error -ss 0${s#*:} -i "$o/${s%:*}.mp4" -frames:v 1 -vf scale=1280:-1 -q:v 4 assets/rewind/$n.jpg; n=$((n+1)); done
node render.mjs video "$o" 2 rewind,ohio
node -e 'const j=require(process.argv[1]+"/jobs.json");require("fs").writeFileSync(process.argv[1]+"/list.txt",j.map(x=>`file ${x.id}.mp4`).join("\n"))' "$o"
ffmpeg -y -v error -f concat -safe 0 -i "$o/list.txt" -c copy "$o/picture.mp4"; ffprobe -v error -show_entries format=duration:stream=nb_frames -of csv=p=0 "$o/picture.mp4"
