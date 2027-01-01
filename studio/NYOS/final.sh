# Final 1080p render.  final.sh <work dir with b/ v/ vo/>  (b = venv with bpy, v = venv with pillow/scipy, vo = narration.wav)
set -e; S=$1; cd "$(dirname "$0")"
PW=1920 $S/b/bin/python plates.py $S/hd/bulge bulge 75 > $S/hd_bulge.log 2>&1; echo BULGE OK
PW=1920 $S/b/bin/python plates.py $S/hd stills > $S/hd_stills.log 2>&1; echo STILLS OK
PLATES=$S/hd $S/v/bin/python mix.py $S/vo/narration.wav audio/times.json $S/mix.wav
PLATES=$S/hd K=1.5 OUTW=1920 CRF=22 $S/v/bin/python film.py audio/times.json video $S/NYOS_1080p.mp4 $S/mix.wav 30
