#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r="$p/review/s2b/clips"
film="$p/work/film"
while read -r role n; do
    fps=60
    if [[ $role == Turntable ]]; then fps=30; fi
    timeout 90 ffmpeg -nostdin -v error -threads 2 -y -framerate "$fps" -i "$film/$role/%03d.jpg" -frames:v "$n" \
        -c:v libx264 -pix_fmt yuv420p -crf 16 -threads 3 -movflags +faststart "$r/$role.mp4"
    found=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames \
        -of default=nw=1:nk=1 "$r/$role.mp4")
    test "$found" -eq "$n"
    printf "%s %s frames at %s fps\n" "$role" "$n" "$fps"
done < "$film/counts.txt"
