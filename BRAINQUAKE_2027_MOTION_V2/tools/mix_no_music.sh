#!/bin/bash
# sound effects only, at the same level they have in the full mix. No music
ffmpeg -v error -y -i assets/audio/sfx.wav -af "atrim=0:48,volume=1.05,volume=${GAIN:-3}dB,aresample=48000,alimiter=limit=0.68:attack=2:release=60:level=false" -c:a pcm_s16le assets/audio/final_mix_no_music.wav
