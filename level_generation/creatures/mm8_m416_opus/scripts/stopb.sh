#!/usr/bin/env bash
# Everything the lead sees at STOP B, from export/mm8_m416.glb: candidate, game shots (two at a time), see-through, gait gates, skin and clip checks. stopb.sh <name>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; n=${1:-b1}; L=$P/work/logs; export TMPDIR=$P/work/tmp; C=$P/../claude_shared; PY=$C/gltf_venv/bin/python
[[ ${NOGAME:-} ]] || { bash $P/scripts/candidate.sh | tail -5; for g in "near near1" "near2 near3" "look attack" "death fight" "run old"; do bash $P/scripts/shoot.sh $n $g 2>&1 | grep -E "^exit|rror"; done; }
$P/py verify_glb.py $P/export/mm8_m416.glb > $L/verify.out 2>&1; $P/py wax.py > $L/wax.out 2>&1
$PY -W ignore $C/gait_gate.py $P/export/mm8_m416.glb > $L/bob.out 2>&1; echo "bob gate exit $?"
for r in "Walking 1.659" "Jog2 2.266"; do set -- $r; $PY -W ignore $C/postprocess/gait_gate.py --world mm8 --model mm8_m416.glb --candidate $P/export/mm8_m416.glb --set walking=Walk2 --set run=$1 --set sprint=Sprint --set stride_length=1.346 --set run_stride_length=$2 --set sprint_stride_length=3.304 > $L/gait_final_$1.out 2>&1; echo "stride gate run=$1 exit $?"; grep -i fail $L/gait_final_$1.out | cut -c1-200; done
bash $P/scripts/holes.sh > /dev/null 2>&1; cat $P/review/see_through.txt; cat $L/verify.out $L/wax.out
