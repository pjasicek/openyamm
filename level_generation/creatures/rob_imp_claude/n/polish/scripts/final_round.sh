#!/usr/bin/env bash
# The install candidate of the texture polish: a full polish round (compose, build_runtime.sh v4, staged viewer,
# check_viewer, before/after cameras) and then the lane's gates on export/rob_imp.glb.
# Usage: final_round.sh <tag>
set -uo pipefail
tag=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
bash "$n/polish/scripts/polish_round.sh" "$tag"
echo "ROUND_EXIT $?"
bash "$n/scripts/gates.sh"
echo "GATES_EXIT $?"
cat "$n/review/gates/summary.txt"
