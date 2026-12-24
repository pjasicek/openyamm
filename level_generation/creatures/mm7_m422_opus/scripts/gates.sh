#!/usr/bin/env bash
# gates.sh [glb]: every check that reads a GLB, at the same time (default: the untextured export)
S=$(dirname "$(realpath "$0")"); C=$S/../..; V=$C/claude_shared/gltf_venv/bin/python; L=$S/../work/logs; G=${1:-$S/../export/mm7_m422_plain.glb}; [[ -z $1 ]] && $V $S/export_plain.py | tail -1
$V $C/opus_wave/check_glb.py $G > $L/g1.log 2>&1 & $V $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m422.glb --candidate $G --set stride_length=${WALK:-1.395} --set run_stride_length=${RUN:-2.205} --set sprint_stride_length=${SPRINT:-2.748} > $L/g2.log 2>&1 & $V $C/claude_shared/gait_gate.py $G > $L/g3.log 2>&1 & timeout 110 bash $C/opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --python $C/opus_wave/see_through.py -- $G > $L/g5.log 2>&1 & $V $S/holes.py > $L/g6.log 2>&1 & wait
for i in 1 2 3 5 6; do tail -${N:-22} $L/g$i.log | cut -c1-230; echo ---; done
