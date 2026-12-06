#!/bin/bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
ffmpeg -v error -y -i "$p/review/playback/Fly-1.webm" -vf 'fps=40,trim=end_frame=90,setpts=N/(40*TB),scale=960:-2' -an -crf 20 -threads 2 -movflags +faststart -pix_fmt yuv420p "$p/review/flight-loop.mp4"
ffprobe -v error -select_streams v -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of json "$p/review/flight-loop.mp4" > "$p/review/playback/compact-flight.json"
ffmpeg -v error -y -i "$p/review/playback/Attack-1.webm" -vf 'fps=40,trim=end_frame=90,setpts=N/(40*TB),scale=960:-2' -an -crf 20 -threads 2 -movflags +faststart -pix_fmt yuv420p "$p/review/playback/bite-loop.mp4"
