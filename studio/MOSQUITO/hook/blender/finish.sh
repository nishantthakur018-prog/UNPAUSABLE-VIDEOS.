#!/bin/bash
# finish.sh <scratch dir>: render 1080x1920, add captions, make hook_3s.mp4 (safe to run again)
set -e; S="$1"; H="$(cd "$(dirname "$0")" && pwd)"; . "$S/town/env.sh"
$PY "$H/hook_real.py" "$S/hook/full" 1080 16 all | grep --line-buffered -E "FRAME|Traceback"
$PY - "$S/hook" <<'P'
import sys, glob, os; from PIL import Image, ImageDraw, ImageFont
S = sys.argv[1]; os.makedirs(S + '/cap', exist_ok=True)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 70)
for n, p in enumerate(sorted(glob.glob(S + '/full/*.png'))):
    t = n / 30; txt = 'This button' if t < 1.2 else 'deletes every' if t < 1.8 else 'mosquito'
    im = Image.open(p).convert('RGB'); ImageDraw.Draw(im).text((540, 1340), txt, font=f, fill='white', anchor='mm', stroke_width=5, stroke_fill=(20, 30, 40)); im.save(S + '/cap/%05d.png' % n)
P
ffmpeg -v error -y -framerate 30 -i "$S/hook/cap/%05d.png" -c:v libx264 -crf 18 -pix_fmt yuv420p "$H/../hook_3s_real.mp4"; echo CLIP DONE
