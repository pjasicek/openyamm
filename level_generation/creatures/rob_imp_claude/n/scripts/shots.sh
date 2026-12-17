#!/usr/bin/env bash
# shots.sh <glb> <out dir> <tag> <clip:time,...> [px]: pose_shot.py renders, one row image per pose in <out dir>/<tag>_rows.png
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
glb=$1; d=$2; tag=$3; poses=$4; px=${5:-500}
mkdir -p "$d"
bash "$n/scripts/B.sh" pose_shot.py "$glb" "$d/$tag" "$poses" "$px" || exit 1
args=()
IFS=',' read -ra P <<< "$poses"
for p in "${P[@]}"; do
  c=${p%%:*}; t=${p#*:}
  python3 "$n/scripts/hstack.py" "$d/row_${tag}_${c}_$t.png" "$d/${tag}_${c}_${t}"_{front,quarter,side,back}.png > /dev/null
  args+=("$tag $c $t=$d/row_${tag}_${c}_$t.png")
done
python3 "$n/scripts/before_after.py" "$d/${tag}_rows.png" "${args[@]}"
