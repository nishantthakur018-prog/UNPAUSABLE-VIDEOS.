#!/bin/bash
# music (ducked a little by the effects) + effects -> final_mix.wav, static gain so the quiet intro stays quiet, true peak under -1.5 dB
M=${1:-assets/audio/music.wav}
ffmpeg -v error -y -i "$M" -i assets/audio/sfx.wav -filter_complex "[1:a]asplit[a][k];[0:a]volume=0.85[m];[m][k]sidechaincompress=threshold=0.12:ratio=2.5:attack=4:release=160[d];[d][a]amix=inputs=2:normalize=0:weights=1 1.05,atrim=0:48,volume=${GAIN:-3}dB,aresample=48000,alimiter=limit=0.68:attack=2:release=60:level=false[o]" -map "[o]" -c:a pcm_s16le assets/audio/mix_tmp.wav && mv assets/audio/mix_tmp.wav assets/audio/final_mix.wav
ffmpeg -hide_banner -i assets/audio/final_mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|LRA:|Peak:"
