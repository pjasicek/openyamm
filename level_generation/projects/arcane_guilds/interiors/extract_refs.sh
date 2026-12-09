#!/bin/bash
# Reference frames of each world's own guild interiors (the house videos) for the Arcane guild interiors, plus the
# videos' size and length. Output: interiors/refs/<world>_<stem>_<n>.png and refs/probe.txt.
A=/home/pjasicek/github/OpenYAMM/assets_dev/worlds
D=/home/pjasicek/github/OpenYAMM/level_generation/projects/arcane_guilds/interiors/refs
mkdir -p "$D"
: > "$D/probe.txt"
for item in "mm6:elemall" "mm6:elemfire" "mm7:water guild" "mm7:fire guild" "mm7:light guild" "mm8:rsplshp"; do
    world=${item%%:*}
    stem=${item#*:}
    video="$A/$world/videos/Houses/$stem.ogv"
    safe=${stem// /_}
    ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate:format=duration \
        -of compact "$video" >> "$D/probe.txt" 2>&1
    echo "^ $world $stem" >> "$D/probe.txt"
    for t in 0.5 3; do
        ffmpeg -v error -y -ss "$t" -i "$video" -frames:v 1 "$D/${world}_${safe}_${t}.png"
    done
done
ls "$D"
