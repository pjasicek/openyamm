#!/usr/bin/env bash
# final_gates.sh: every gate on export/mm7_m254_opus.glb -> work/gates/fin_*.txt. Own gates read the frozen shape and clips, which export.py proves to be the GLB's.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; C=$P/..; G=$P/export/mm7_m254_opus.glb; W=$P/work/gates; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=2; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
$P/scripts/gates.sh $G
$PY $C/claude_shared/texture_quality.py $G > $W/fin_texture.txt 2>&1 &
$PY $C/opus_wave/motion_trace/arm_spin.py $G > $W/fin_arm_spin.txt 2>&1 &
$P/scripts/run.sh wobble.py > /dev/null 2>&1 &
$P/scripts/run.sh blow.py > $W/fin_blow.txt 2>&1 &
$P/scripts/run.sh look.py yaw=30 pitch=12 > $W/fin_look.txt 2>&1 &
$P/scripts/run.sh see.py > $W/fin_see_own.txt 2>&1 &
wait
$C/opus_wave/wave_heavy.sh h 4 /snap/bin/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $G > $W/fin_see.txt 2>&1
echo FGDONE
