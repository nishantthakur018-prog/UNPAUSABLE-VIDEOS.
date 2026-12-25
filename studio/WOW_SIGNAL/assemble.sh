#!/bin/bash
# assemble.sh <shots dir> <out dir>: join the shots in film order, add the mix, write a master and a copy under 95 MB
set -e
cd "$(dirname "$0")"; S=$1; O=$2; mkdir -p "$O"
python3 -c "import json,sys;[print(f\"file '{j['id']}.mp4'\") for j in json.load(open(sys.argv[1]+'/jobs.json'))]" "$S" > "$S/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$S/list.txt" -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$O/The_Wow_Signal_master.mp4"
B=${3:-700k}
for p in 1 2; do ffmpeg -v error -y -i "$O/The_Wow_Signal_master.mp4" -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v $B -maxrate 6M -bufsize 12M -pix_fmt yuv420p -pass $p -passlogfile "$S/x264" $([ $p = 1 ] && echo "-an -f null /dev/null" || echo "-af volume=-0.6dB -c:a aac -b:a 192k -movflags +faststart $O/The_Wow_Signal.mp4"); done
ls -la "$O"/*.mp4
