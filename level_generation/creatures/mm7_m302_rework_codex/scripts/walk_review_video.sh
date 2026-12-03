#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/viewer.py
scripts/browser.sh node scripts/capture.mjs --walk-revision
ffmpeg -hide_banner -loglevel error -y -stream_loop 3 -framerate 48 -i 'work/r2_walk_frames/%02d.png' \
   -frames:v 192 -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -threads 3 -c:v libx264 -crf 17 -pix_fmt yuv420p \
   -movflags +faststart review/walk_review2/walk_1x.mp4
ffprobe -v error -show_entries stream=codec_name,avg_frame_rate,nb_frames,duration,width,height -of json \
   review/walk_review2/walk_1x.mp4 >review/walk_review2/video.json
