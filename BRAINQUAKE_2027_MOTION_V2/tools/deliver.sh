#!/bin/bash
# upload-size picture (one encode), then the two versions: with music, and effects only
cd "$(dirname "$0")/.."; P=output/parts; F=output/final
ffmpeg -v error -y -f concat -safe 0 -i $P/list.txt -an -vf setpts=N/30/TB -r 30 -c:v libx264 -preset medium -crf 19 -maxrate 13M -bufsize 26M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -profile:v high -g 60 $P/picture.mp4 || exit 1
for v in "final_mix.wav GIVE_ME_2026_BACK_V2" "final_mix_no_music.wav GIVE_ME_2026_BACK_V2_NO_MUSIC"; do set -- $v
 ffmpeg -v error -y -i $P/picture.mp4 -i assets/audio/$1 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 48 -movflags +faststart $F/$2.mp4; done
