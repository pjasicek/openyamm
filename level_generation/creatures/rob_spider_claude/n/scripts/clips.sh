#!/usr/bin/env bash
# Export anim_<tag>.blend to GLB and render clay clip sheets: review/clips_<tag>_{a,b}.png. Usage: clips.sh <tag>
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
T=$1
bash "$n/scripts/B.sh" export_anim.py "$T" || exit 1
mkdir -p "$n/review/clips_$T"
bash "$n/scripts/B.sh" render_clips.py "$n/work/anim_$T.glb" "$n/review/clips_$T/c" \
  Standing,Fidget,Attack,Hit,Death,Walk2,Run2,Sprint -y | grep -c CLIP
bash "$n/scripts/clip_sheet.sh" "$n/review/clips_$T" c "$n/review/clips_${T}_a.png" Standing Fidget Attack Hit
bash "$n/scripts/clip_sheet.sh" "$n/review/clips_$T" c "$n/review/clips_${T}_b.png" Death Walk2 Run2 Sprint
