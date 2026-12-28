#!/usr/bin/env bash
# gates.sh: own gates per clip side by side, then the shared tools on export/clay.glb; everything into work/gates/.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; W=$P/work/gates; O=$P/../opus_wave; S=$P/../claude_shared; PY=$S/gltf_venv/bin/python; G=${1:-$P/export/clay.glb}; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=2
for k in Standing Walk2 Running Sprint Attack Hit Fidget Death Dead; do "$P/scripts/run.sh" gates.py $k > $W/own_$k.txt 2>&1 & done
$PY -B $O/motion_trace/scan.py $G > $W/scan.txt 2>&1 &
$PY -B $O/motion_trace/toe_drag.py $G Walk2:1.38 Running:2.0 Sprint:2.45 > $W/toe_drag.txt 2>&1 &
$PY -B $O/check_glb.py $G > $W/check_glb.txt 2>&1 &
$PY -B $S/gait_gate.py $G > $W/gait1.txt 2>&1 &
$PY -B $S/postprocess/gait_gate.py --world mm7 --model mm7_m254.glb --candidate $G --set run=Running --set stride_length=1.38 --set run_stride_length=2.0 --set sprint_stride_length=2.45 > $W/gait2.txt 2>&1 &
wait
