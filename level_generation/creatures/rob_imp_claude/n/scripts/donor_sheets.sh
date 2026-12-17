#!/usr/bin/env bash
# Clay strip sheets of the donor probes: one row per clip and view (6 frames), stacked per donor.
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
d=$n/review/donor
for pre in garg imp9; do
  args=()
  for f in "$d"/${pre}_*_front_0.png; do
    clip=$(basename "$f" _front_0.png); clip=${clip#${pre}_}
    for v in front side; do
      python3 "$n/scripts/hstack.py" "$d/row_${pre}_${clip}_$v.png" "$d/${pre}_${clip}_${v}"_{0,1,2,3,4,5}.png > /dev/null
      args+=("$pre $clip $v=$d/row_${pre}_${clip}_$v.png")
    done
  done
  python3 "$n/scripts/before_after.py" "$n/review/donor_${pre}.png" "${args[@]}"
done
