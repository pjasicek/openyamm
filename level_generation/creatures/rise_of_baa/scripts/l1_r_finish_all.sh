#!/bin/bash
# Lane L1 batch 2: l1_r_finish.py for the given tiers, in parallel; logs in rise_of_baa/work_l1/finish_<fam>_<sub>.txt.
#     l1_r_finish_all.sh <family:sub:set> ...
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1
for spec in "$@"; do
    IFS=: read -r fam sub set <<< "$spec"
    tag=$sub
    [ "$sub" = "." ] && tag=a
    python3 $S/l1_r_finish.py "$fam" "$sub" "$set" > "$W/finish_${fam}_${tag}.txt" 2>&1 &
done
wait
grep -H -E "IoU|fitted|holes>=50px [1-9]|Error|not finished" $W/finish_*.txt | grep -v "raw IoU" | sed 's|.*/finish_||'
