#!/usr/bin/env bash
# Runtime build from the locked UV blend and an anim blend, then the gates and the viewer shots.
# Usage: rebuild_review.sh <anim blend> <revision>
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude
timeout 1700 bash "$n/scripts/build_runtime.sh" "$n/work/uv_v1.blend" "$1" > "$n/work/build_runtime_$2.log" 2>&1
echo "BUILD $?"
grep -E "ROUND|LADDER|WINDING|escaping|stretching" "$n/work/build_runtime_$2.log" | cut -c1-120
bash "$n/scripts/gates.sh"
cp "$n/review/gates/summary.txt" "$n/review/gates/summary_$2.txt"
timeout 1500 bash "$n/scripts/review_shots.sh" "$2" 2>&1 | tail -4
echo ALLDONE
