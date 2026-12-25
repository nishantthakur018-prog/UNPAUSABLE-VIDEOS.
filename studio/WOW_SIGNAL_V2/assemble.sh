#!/bin/bash
# assemble.sh <picture.mp4> <out dir>: add the mix; write the YouTube upload file (8 Mbit/s) and a light copy under 95 MB
set -e; cd "$(dirname "$0")"; P=$1; O=$2; mkdir -p "$O"; A="-map 0:v -map 1:a -af volume=1.8dB -ar 48000 -shortest -movflags +faststart"
ffmpeg -v error -y -i "$P" -i audio/mix.wav $A -c:v libx264 -preset faster -b:v 8M -maxrate 16M -bufsize 24M -pix_fmt yuv420p -c:a aac -b:a 320k "$O/The_Wow_Signal_V2_upload.mp4"
L="-vf hqdn3d=3:2:5:4 -c:v libx264 -preset medium -b:v ${3:-830k} -maxrate 5M -bufsize 10M -pix_fmt yuv420p -passlogfile $O/x264"
ffmpeg -v error -y -i "$O/The_Wow_Signal_V2_upload.mp4" $L -pass 1 -an -f null /dev/null
ffmpeg -v error -y -i "$O/The_Wow_Signal_V2_upload.mp4" $L -pass 2 -c:a aac -b:a 160k -movflags +faststart "$O/The_Wow_Signal_V2.mp4"
rm -f "$O"/x264*; ls -la "$O"/*.mp4
