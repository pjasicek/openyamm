#!/usr/bin/env bash
# Everything the lead sees at STOP B, from export/mm8_m464.glb: candidate, game shots (two at a time), see-through, gait gate, skin and clip checks. stopb.sh <name>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus; n=${1:-b1}; L=$P/work/logs; export TMPDIR=$P/work/tmp
bash $P/scripts/candidate.sh | tail -2
for g in "near near1" "near2 near3" "look attack" "death fight" "old"; do bash $P/scripts/shoot.sh $n $g 2>&1 | grep -E "^exit|rror"; done
$P/py verify_glb.py $P/export/mm8_m464.glb > $L/verify.out 2>&1; $P/py wax.py > $L/wax.out 2>&1
python3 -B $P/../claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m464.glb --candidate $P/export/mm8_m464.glb --set walking=Walking --set run=Running --set stride_length=1.1411 --set run_stride_length=2.1425 > $L/gait_final.out 2>&1; tail -3 $L/gait_final.out
bash $P/scripts/holes.sh > /dev/null 2>&1; cat $P/review/see_through.txt; cat $L/verify.out $L/wax.out
