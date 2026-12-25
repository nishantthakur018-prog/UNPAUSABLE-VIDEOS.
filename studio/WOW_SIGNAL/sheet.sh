#!/bin/sh
# sheet.sh <stilldir> : contact sheets of 12 with names
cd "$1"; rm -f sheet*.jpg; ffmpeg -y -v error -pattern_type glob -i '*.jpg' -vf "scale=640:-1,tile=3x5:padding=4" sheet%d.jpg; ls *.jpg | grep -v sheet
