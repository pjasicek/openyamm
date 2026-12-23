#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# shared gates on a GLB (default: the clay export): gates.sh [glb]
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; C=${P%/*}; PY=$C/claude_shared/gltf_venv/bin/python; G=${1:-$P/work/clay.glb}
[ -z "$1" ] && $PY $S/export.py $G
$C/opus_wave/heavy3.sh 6 $PY $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m428.glb --candidate $G --set walking=Walk2 --set run=Running > $P/review/gait_gate.txt 2>&1 &
$C/opus_wave/heavy3.sh 6 timeout 400 /snap/bin/blender --background --factory-startup --threads 6 --python $C/claude_shared/look_check.py -- $G $P/review/look.png --size 420 --turns "0,0;45,0;-45,0;60,0;-60,0;45,-20;-45,20;0,25;0,-25" > $P/work/logs/look 2>&1 &
wait; tail -28 $P/review/gait_gate.txt; tail -3 $P/work/logs/look
