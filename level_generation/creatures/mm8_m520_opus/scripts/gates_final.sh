#!/usr/bin/env bash
# gates_final.sh: all gates on export/mm8_m520.glb; logs work/logs/final/, summary summary.txt, ends with GATESDONE
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m520_opus; G=$P/export/mm8_m520.glb; L=$P/work/logs/final; mkdir -p $L; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3
W=2.24; RS=4.1
$P/pl gates.py > $L/gates.txt 2>&1 & $P/pl blow.py > $L/blow.txt 2>&1 &
$PY $C/opus_wave/check_glb.py $G > $L/check_glb.txt 2>&1 &
$PY $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m520.glb --candidate $G --set walking=Walking --set run=Jog --set scale=127.47391374060409 --set stride_length=$W --set run_stride_length=$RS > $L/gait1.txt 2>&1 &
$PY $C/claude_shared/gait_gate.py --help > $L/gait2_help.txt 2>&1 &
$PY $C/opus_wave/motion_trace/scan.py $G > $L/scan.txt 2>&1 &
$PY $C/opus_wave/motion_trace/toe_drag.py $G Walking:$W Jog:$RS > $L/toe.txt 2>&1 &
$PY $C/claude_shared/look_check.py --help > $L/look_help.txt 2>&1 &
wait
# holes, sway, energy, look limits
$PY $C/claude_shared/gait_gate.py $G > $L/gait2.txt 2>&1 &
$P/pl look_gate.py 18,6 > $L/look.txt 2>&1 &
$P/pl energy.py mm8_m520_opus ../export/mm8_m520.glb ../export/mm8_m520_boulder.glb R 0.9667 Attack Boulder > $L/energy.txt 2>&1 &
$C/opus_wave/wave_heavy.sh h 4 /snap/bin/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $G > $L/see.txt 2>&1 &
wait
$C/opus_wave/wave_heavy.sh h 4 /snap/bin/blender --background --factory-startup --threads 2 --python-exit-code 1 --python $P/scripts/look_check.py -- $G $P/review/stopB/look_limits.png --turns "18,0;-18,0;18,-6;-18,-6;18,6;-18,6;0,-6;0,6" --size 480 > $L/look_check.txt 2>&1
$PY $C/claude_shared/texture_quality.py $G > $L/texture.txt 2>&1; $PY $P/scripts/wobble.py $G Standing Walking Jog Running Sprint Attack Hit Fidget Death > $L/wobble.txt 2>&1; echo GATESDONE
