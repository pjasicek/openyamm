#!/usr/bin/env bash
[[ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/PAUSE ]] && { echo "paused: work/PAUSE exists"; exit 0; }
# final_gates.sh: every gate on export/mm8_m432.glb -> work/logs/fin_*.log (see-through: one job per LOD)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m432_opus; G=$P/export/mm8_m432.glb; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G; $PY $P/scripts/verify_glb.py $G 2>&1 | tail -10
python3 -B $P/scripts/bind.py ${ROWS:-$P/../../../assets_dev/worlds/mm8/models/actors.yml} $P/work/tmp/actors_gate.yml || cp ${ROWS:-$P/../../../assets_dev/worlds/mm8/models/actors.yml} $P/work/tmp/actors_gate.yml; $PY $P/scripts/gait_rows.py $P/work/tmp/actors_gate.yml $G 2>&1 | tail -24      # rows already bound: bind.py stops, the live ones are judged
for l in LOD0 LOD1 LOD2 LOD3; do bash $C/opus_wave/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $G $l > $L/fin_see_$l.log 2>&1 & done; wait
for l in LOD0 LOD1 LOD2 LOD3; do echo "== $l"; grep "^SEE\|Error\|TOTAL\|total\|rays" $L/fin_see_$l.log | cut -c1-260 | head -9; done      # largest groups first: never tail, it hides them
