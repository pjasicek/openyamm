#!/usr/bin/env bash
# gates.sh <glb>: check_glb, verify_glb, both gait gates and the shared see_through (its own default samples) on every colour level -> work/reduce/holes/shared_<LOD>.log; two Blender jobs at a time
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m174_opus; G=$1; L=$P/work/reduce/holes; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$PY $C/opus_wave/check_glb.py $G; $PY $P/scripts/verify_glb.py $G 2>&1 | tail -10
$PY $C/claude_shared/gait_gate.py $G | tail -6; echo "gait_gate exit ${PIPESTATUS[0]}"
$PY $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m174.glb --candidate $G --set walking=Walking --set run=Running --set scale=118.7 --set stride_length=1.215 --set run_stride_length=1.62 2>&1 | tail -14
for l in LOD1 LOD2 LOD3 LOD0; do bash $C/opus_wave/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 4 --python $C/opus_wave/see_through.py -- $G $l > $L/shared_$l.log 2>&1; echo "== $l"; grep "Error\|rays" $L/shared_$l.log | cut -c1-260 | tail -4; done
