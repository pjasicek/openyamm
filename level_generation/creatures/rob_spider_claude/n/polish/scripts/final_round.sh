#!/usr/bin/env bash
# The install candidate of the spider texture polish (rob_POLISH): round.sh with the installed r5 clips and the widow
# abdomen spec (README r5), then the gates for both models.
# Usage: final_round.sh <tag>
set -uo pipefail
tag=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
ABD=1.3,1.8,1.75,20,0.035 ANIM_A=v16 ANIM_W=w5 bash "$n/scripts/round.sh" "$tag"
echo "ROUND_EXIT $?"
for m in rob_spider rob_spider_widow; do
  bash "$n/scripts/gates.sh" "$m"
  echo "GATES_EXIT $m $?"
  cat "$n/review/gates/$m/summary.txt"
done
