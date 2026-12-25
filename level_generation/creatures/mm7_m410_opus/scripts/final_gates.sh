#!/usr/bin/env bash
# final_gates.sh: every gate on export/mm7_m410.glb -> work/logs/fin_*.log (see-through: one job per LOD)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m410_opus; G=$P/export/mm7_m410.glb; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G; $PY $P/scripts/verify_glb.py $G 2>&1 | tail -10
$PY $C/claude_shared/gait_gate.py $G; echo "gait_gate exit $?"
$PY $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m410.glb --candidate $G --set walking=Walking --set run=Jog --set sprint=Sprint --set sprint_stride_length=3.35 --set scale=112.3 --set stride_length=1.66 --set run_stride_length=3.10 2>&1 | tail -14
for l in LOD0 LOD1 LOD2 LOD3; do bash $C/opus_wave/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $G $l > $L/fin_see_$l.log 2>&1 & done; wait
for l in LOD0 LOD1 LOD2 LOD3; do echo "== $l"; grep "^SEE\|Error\|TOTAL\|total\|rays" $L/fin_see_$l.log | cut -c1-260 | tail -9; done
