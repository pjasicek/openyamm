#!/bin/bash
# Lane L1 batch 2: rank every RUN 2 draft per view by IoU (raw and after the uniform fit) for the given tiers, in
# parallel; one log per tier in rise_of_baa/work_l1/rank_<family>_<sub>.txt.
#     l1_r_rank_all.sh <family:sub:set> ...
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1
for spec in "$@"; do
    IFS=: read -r fam sub set <<< "$spec"
    tag=$sub
    [ "$sub" = "." ] && tag=a
    bash $S/l1_r_gate.sh "$fam" "$sub" "$set" run2 > "$W/rank_${fam}_${tag}.txt" 2>&1 &
done
wait
grep -H -E "==|raw" $W/rank_*.txt | sed 's|.*/rank_||'
