#!/bin/bash
# Lane M1 (T2R, 2026-12-12): one Codex run (run1 or run2) for several tiers of a family in parallel (codex_slot.sh
# queues them); logs in rise_of_baa/work_m1/<family>_<tier>_<run>.log.
#     m1_run_tiers.sh <family> <run1|run2> <sub>:<set>:"<tier name>" ...
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_m1
FAM=$1
RUN=$2
shift 2
for spec in "$@"; do
    IFS=: read -r sub set name <<< "$spec"
    tag=$sub
    [ "$sub" = "." ] && tag=a
    bash $S/l1_r_run.sh "$FAM" "$sub" "$set" "$RUN" "$name" > "$W/${FAM}_${tag}_${RUN}.log" 2>&1 &
done
wait
echo "$FAM $RUN done"
