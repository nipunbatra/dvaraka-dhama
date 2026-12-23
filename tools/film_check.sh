#!/bin/bash
# contact sheet of a finished film: tools/film_check.sh film/x.mp4 out.jpg
o=$(mktemp -d); i=0; for t in 3 9.5 13 19 24 30 36 41 45 50 55 60 64 70 77 84 92 100 104 108 115 121 128 131 137 144 152 155 159 163 167 170.5; do i=$((i+1)); echo "$t $(printf %02d $i)"; done | xargs -P 8 -n 2 bash -c 'ffmpeg -y -v error -ss $2 -i "$0" -frames:v 1 -vf scale=640:-1 $1/f$3.jpg' "$1" "$o"
ffmpeg -y -v error -framerate 1 -i $o/f%02d.jpg -vf "tile=4x8:padding=4" -frames:v 1 -update 1 "$2"; rm -r "$o"
