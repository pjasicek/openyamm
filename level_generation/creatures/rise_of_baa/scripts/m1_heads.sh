#!/bin/bash
# Lane M1 (T2R, 2026-12-12): prepare and run the head-master Codex jobs of several tiers in parallel
# (m1_head_prep.py, then m1_head_run.sh; codex_slot.sh queues them). Logs in rise_of_baa/work_m1/<family>_head_<sub>.log
#     m1_heads.sh <family> <base head name> <x0,y0,x1,y1> "<base shape>" <sub>|<set>|<tier label>|<look> ...
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_m1
FAM=$1
BASE=$2
BOX=$3
SHAPE=$4
shift 4
for spec in "$@"; do
    IFS='|' read -r sub set label look <<< "$spec"
    tag=$sub
    [ "$sub" = "." ] && tag=a
    python3 $S/m1_head_prep.py "$FAM" "$sub" "$set" "$BASE" "$BOX" "$label" "$SHAPE" "$look" || exit 2
    bash $S/m1_head_run.sh "$FAM" "$sub" "$set" "$BASE" > "$W/${FAM}_head_${tag}.log" 2>&1 &
done
wait
echo "$FAM heads done"
