#!/usr/bin/env bash
# Run in a heavy slot. One complete cycle contains 48 unique display times.
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
node scripts/12_shots.mjs --walk
ffmpeg -hide_banner -loglevel error -y -stream_loop 3 -framerate 48 -i 'work/walk_frames/%02d.png' -frames:v 192 -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -threads 3 -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart review/walk_revision1/walk_1x.mp4
ffprobe -v error -show_entries stream=codec_name,avg_frame_rate,nb_frames,duration,width,height -of json review/walk_revision1/walk_1x.mp4 > review/walk_revision1/video_stream.json
python3 scripts/19_frames.py
ffmpeg -hide_banner -loglevel error -y -stream_loop 2 -framerate 8 -i 'work/native_walk_frames/%d.png' -frames:v 144 -vf fps=48 -threads 2 -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart review/walk_revision1/native_1x.mp4
