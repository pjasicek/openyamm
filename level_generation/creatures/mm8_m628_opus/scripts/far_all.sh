#!/usr/bin/env bash
# far_all.sh: every far level on every frame of every clip from four sides in all three colours, joints and flicker -> review/far/numbers/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; N=$P/review/far/numbers; mkdir -p $N
python3 $P/scripts/far_joints.py 1 2 3 > $N/joints.txt 2>&1; python3 $P/scripts/far_flicker.py > $N/flicker.txt 2>&1
for t in a b c; do for l in 3 2 1; do TIER=$t python3 $P/scripts/far_cmp.py $l all > $N/all_${l}_$t.txt 2>&1; done; done; echo done > $N/done.txt
