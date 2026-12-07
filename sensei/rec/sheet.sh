#!/bin/sh
# sheet.sh NAME [p1 p2 p3 p4 p5 p6]  -> sheets/NAME.png (3x2 grid of frames)
cd "$(dirname "$0")/.."
n=$1; shift
[ $# -eq 0 ] && set -- 0.12 0.30 0.48 0.64 0.80 0.97
f=out/$n.mp4; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
i=0; for p in "$@"; do t=$(echo "$d*$p" | bc -l); ffmpeg -loglevel error -y -ss $t -i $f -frames:v 1 -vf scale=640:-1 sheets/$n-$i.png; i=$((i+1)); done
ffmpeg -loglevel error -y -i sheets/$n-0.png -i sheets/$n-1.png -i sheets/$n-2.png -i sheets/$n-3.png -i sheets/$n-4.png -i sheets/$n-5.png \
  -filter_complex "[0][1][2]hstack=3[a];[3][4][5]hstack=3[b];[a][b]vstack" sheets/$n.png
rm -f sheets/$n-[0-9].png
