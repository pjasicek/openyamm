#!/bin/bash
# sculpt parts given as script:arg, then visible groups of them, mesh, rig: all.sh "skull bones:arm armour:crown" "head jaw"
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus
for k in $1; do python3 $S/scripts/${k%%:*}.py $([ "$k" != "${k#*:}" ] && echo ${k#*:}) > $S/work/logs/b_${k#*:}.log 2>&1 || echo "FAILED $k" & done; wait
for g in $2; do python3 $S/scripts/visible.py $g > $S/work/logs/v_$g.log 2>&1 || echo "FAILED $g" & done; wait
bash $S/scripts/mk.sh
