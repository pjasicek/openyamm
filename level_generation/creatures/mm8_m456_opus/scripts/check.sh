#!/bin/bash
# Every number of STOP A into work/logs: check.sh (about 5 minutes; no other build beside it)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m456_opus; S=$P/scripts; PY=$C/claude_shared/gltf_venv/bin/python; L=$P/work/logs; mkdir -p $L
bash $S/quick.sh > $L/quick.log 2>&1; $PY $C/opus_wave/check_glb.py $P/export/clay.glb > $L/check_glb.log 2>&1
$PY $S/gates.py Standing Fidget Hit > $L/g1.log 2>&1 & $PY $S/gates.py Attack Dead Walking > $L/g2.log 2>&1 & $PY $S/gates.py Running Sprint Death > $L/g3.log 2>&1 & wait
$PY $S/headhits.py Standing Walking Running Sprint Attack Hit Fidget Death Dead > $L/head.log 2>&1; $PY $S/headhits.py turn Standing Walking Attack Fidget > $L/head_turn.log 2>&1; $PY $S/see.py > $L/see.log 2>&1
$PY $S/sword_glb.py > $L/sword.log 2>&1; $PY $S/clay_glb.py $P/export/clay_figure.glb nosword >> $L/sword.log 2>&1; $PY $S/detail.py > $L/detail.log 2>&1; $PY $S/fall.py > $L/fall.log 2>&1; $PY $S/stopa.py > $L/stopa.log 2>&1; tail -3 $L/stopa.log; echo DONE
