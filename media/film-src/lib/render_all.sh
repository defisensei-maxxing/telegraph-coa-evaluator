#!/usr/bin/env bash
# render_all.sh <dir> <dur> [parts]: render page in parallel chunks, concat to <dir>/silent.mp4
set -e; D=$1; DUR=$2; P=${3:-4}; mkdir -p $D/parts; rm -f $D/parts/*.mp4
for i in $(seq 0 $((P-1))); do
  a=$(python3 -c "print(round($DUR*$i/$P*30)/30)"); b=$(python3 -c "print(round($DUR*($i+1)/$P*30)/30)")
  python3 lib/render.py video $D/index.html $D/parts/p$i.mp4 $a $b &
done; wait
ls $D/parts/p*.mp4 | sort -V | sed 's/^/file /' | sed "s|file $D/parts/|file |" > $D/parts/list.txt
(cd $D/parts && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy ../silent.mp4)
ffprobe -v error -show_entries format=duration -of csv=p=0 $D/silent.mp4
