#!/bin/bash
# Clips, then every light check side by side. check.sh [skip-clips]. Logs in work/tmp/. A few minutes, no Blender.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; S=$P/scripts; C=$P/..; PY=$C/claude_shared/gltf_venv/bin/python; T=$P/work/tmp; export OMP_NUM_THREADS=1
[ "$1" = skip-clips ] || $PY $S/clips.py > $T/clips.log 2>&1 || { tail -5 $T/clips.log; exit 1; }
$PY $S/gates.py Standing > $T/g1.log 2>&1 & $PY $S/gates.py Attack Hit Dead Cast > $T/g2.log 2>&1 & $PY $S/gates.py Walking Running Sprint > $T/g3.log 2>&1 & $PY $S/gates.py Fidget > $T/g4.log 2>&1 & $PY $S/gates.py Death > $T/g5.log 2>&1 &
$PY $S/turned.py head > $T/head.log 2>&1 & $PY $S/turned.py see > $T/see.log 2>&1 &
wait; $PY $S/clay_glb.py > $T/glb.log 2>&1; $PY $C/claude_shared/gait_gate.py $P/export/clay.glb > $T/gait.log 2>&1; $PY $S/cut.py > $T/cut.log 2>&1
grep -h "==\|FAIL\|LOOK\|GATES\|Error\|at rest\|head: up\|feet down" $T/g1.log $T/g2.log $T/g3.log $T/g4.log $T/g5.log; grep -v rozen $T/head.log; grep -v rozen $T/see.log | head -14; grep -v rozen $T/gait.log; cat $T/glb.log | grep -v rozen
