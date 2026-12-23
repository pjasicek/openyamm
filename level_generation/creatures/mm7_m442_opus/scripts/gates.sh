#!/usr/bin/env bash
# gates.sh: gates on export/mm7_m442.glb: check_glb, gait gate, see_through on every LOD -> work/logs/gates_*.log, summary on the terminal
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m442_opus; C=$P/..; O=$C/opus_wave; L=$P/work/logs; export TMPDIR=$P/work/tmp; PY=$C/claude_shared/gltf_venv/bin/python
$PY -B $O/check_glb.py $P/export/mm7_m442.glb > $L/gates_check.log 2>&1; $PY -B $O/check_glb.py $P/export/mm7_m442_sickle.glb > $L/gates_check_sickle.log 2>&1; bash $P/scripts/gait.sh $P/export/mm7_m442.glb > $L/gates_gait.log 2>&1
for l in ${*:-LOD0 LOD1 LOD2 LOD3}; do $O/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 2 --python-exit-code 1 --python $O/see_through.py -- $P/export/mm7_m442.glb $l > $L/gates_see_$l.log 2>&1 & done; wait
grep -hE "RESULT|FAIL|WARN" $L/gates_check.log $L/gates_check_sickle.log | head -20; tail -3 $L/gates_gait.log | cut -c1-300; grep -h "^SEE" $L/gates_see_LOD*.log | grep -E "rays|^SEE    " | cut -c1-170 | head -40
