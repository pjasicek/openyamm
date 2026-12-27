#!/usr/bin/env bash
# after_toe.sh: once, in ONE local heavy slot (GB=12 any.sh bash after_toe.sh): moves the five toe vertices, bakes the shard with the left boot and the AO of the Body set again, renders the boots views for the paint.
set -euo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; S=$D/scripts; L=$D/work/logs; PY="$D/../claude_shared/gltf_venv/bin/python -W ignore"; B="/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python"; export TMPDIR=$D/work/tmp
$B $S/toe_fix.py -- apply > $L/toe_fix.log 2>&1; grep "APPLIED\|after" $L/toe_fix.log
$B $S/bake.py -- Body 2/3 > $L/bake_py_Body_2_3.log 2>&1; grep BAKED $L/bake_py_Body_2_3.log
$B $S/bake.py -- Body ao > $L/bake_py_Body_ao.log 2>&1; grep BAKED $L/bake_py_Body_ao.log
$PY $S/bake_join.py Body 3
rm -f /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus/work/Body_normal_raw.png
$PY $S/clean_normal.py Body; $PY $S/matcol.py Body
$B $S/repaint_views.py -- boots > $L/repaint_boots.log 2>&1; grep "SET" $L/repaint_boots.log
