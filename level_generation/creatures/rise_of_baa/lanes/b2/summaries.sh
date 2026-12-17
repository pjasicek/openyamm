#!/usr/bin/env bash
# Lane B2: summary of each family's base and T export (materials, meshes, primitives, clips, images).
set -uo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
sum=$c/rob_rat_claude/scripts/glb_summary.py
for f in "$@"; do
  p=$c/rob_${f}_claude
  for g in "$p"/base/*.glb; do
    echo "=========== $f base $(basename "$g")"
    python3 "$sum" "$g" | grep -v "^image" | grep -v "^mat .*_[bc]\b" | cut -c1-260
  done
done
