#!/usr/bin/env bash
# Sheet of render_clips.py output: one row per clip and view. Usage: clip_sheet.sh <dir> <prefix> <out png> <clip> ...
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
d=$1; pre=$2; out=$3; shift 3
args=()
for clip in "$@"; do
  for v in front quarter side; do
    [[ -f "$d/${pre}_${clip}_${v}_0.png" ]] || continue
    python3 "$n/scripts/hstack.py" "$d/row_${pre}_${clip}_$v.png" "$d/${pre}_${clip}_${v}"_{0,1,2,3,4,5}.png > /dev/null
    args+=("$pre $clip $v=$d/row_${pre}_${clip}_$v.png")
  done
done
python3 "$n/scripts/before_after.py" "$out" "${args[@]}"
