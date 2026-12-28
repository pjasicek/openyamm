#!/bin/bash
# gates of STOP A on the grey GLB; run through lane_e.sh server 4. Results in work/cr/gates/
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra
PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
G=$P/review/stop_a/mm7_m214_astra.glb
O=$P/work/cr/gates
export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2
unset ASTRA_FINAL
mkdir -p $O
$PY $P/scripts/arm_check.py > $O/arm_in_body.txt 2>&1 &
$PY $P/scripts/check_glb.py $G > $O/check_glb.txt 2>&1 &
$PY $P/scripts/gait_gate.py $G > $O/gait_gate.txt 2>&1 &
$PY $P/scripts/scan.py $G > $O/scan.txt 2>&1 &
$PY $P/scripts/arm_spin.py > $O/arm_spin.txt 2>&1 &
$PY $P/scripts/energy.py > $O/energy.txt 2>&1 &
$PY $P/scripts/cloth_motion.py > $O/cloth_motion.txt 2>&1 &
wait


/snap/bin/blender --background --factory-startup --threads 4 --python $P/scripts/look_check.py -- $G $O/look.png --turns=-30,-15\;-30,15\;30,-15\;30,15 --size 340 --cols 4 > $O/look.txt 2>&1 &
wait
echo done
