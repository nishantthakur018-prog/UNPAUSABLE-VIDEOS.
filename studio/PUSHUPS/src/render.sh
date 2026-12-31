#!/bin/bash
# Small preview frames, safe to run again (finished frames are skipped).  render.sh <scratch dir>
S="$1"; R="$(cd "$(dirname "$0")" && pwd)"; . $S/town/env.sh; mkdir -p $S/push/prev
$PY "$R/preview.py" $S/push/prev $S/bp3d 360 8 $S/push/times.json >> $S/push/prev.log 2>&1 && echo PREVIEW FRAMES DONE
