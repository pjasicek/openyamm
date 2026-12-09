#!/bin/bash
# Encodes each Codex interior (raw/<name>.png) as a house video like the worlds' own: 460x344 Theora at 15 fps,
# 4 seconds, a gentle 4-second brightness pulse so the magic light breathes (the loop's ends match), and a silent
# Vorbis track as the original house videos carry. Output: out/<name>.ogv and out/<name>.png (the 460x344 still).
D=/home/pjasicek/github/OpenYAMM/level_generation/projects/arcane_guilds/interiors
mkdir -p "$D/out"
for name in arc6int arc7int arc8int; do
    ffmpeg -v error -y -i "$D/raw/$name.png" -vf "scale=460:344:flags=lanczos" "$D/out/$name.png"
    ffmpeg -v error -y -loop 1 -framerate 15 -t 4 -i "$D/out/$name.png" \
        -f lavfi -t 4 -i anullsrc=channel_layout=stereo:sample_rate=22050 \
        -vf "eq=brightness='0.025*sin(2*PI*t/4)':eval=frame,format=yuv420p" \
        -c:v libtheora -q:v 8 -c:a libvorbis -q:a 2 -shortest "$D/out/$name.ogv"
    ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact \
        "$D/out/$name.ogv"
done
