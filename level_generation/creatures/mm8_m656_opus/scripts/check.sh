#!/bin/bash
# Clips, then every light check side by side. check.sh [skip-clips]. Logs in work/tmp/. About 2 minutes, no Blender.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; S=$P/scripts; C=$P/..; PY=$C/claude_shared/gltf_venv/bin/python; T=$P/work/tmp
[ "$1" = skip-clips ] || $PY $S/clips.py > $T/clips.log 2>&1 || { tail -5 $T/clips.log; exit 1; }
$PY $S/gates.py Standing Fidget > $T/g1.log 2>&1 & $PY $S/gates.py Attack Hit Dead > $T/g2.log 2>&1 & $PY $S/gates.py Walking Running Sprint Death > $T/g3.log 2>&1 &
$PY $S/turned.py head > $T/head.log 2>&1 & $PY $S/turned.py see > $T/see.log 2>&1 & $PY $S/turned.py blow > $T/blow.log 2>&1 &
wait; $PY $S/clay_glb.py > $T/glb.log 2>&1; $PY $C/claude_shared/gait_gate.py $P/export/clay.glb > $T/gait.log 2>&1
grep -h "==\|FAIL\|LOOK\|GATES\|Error" $T/g1.log $T/g2.log $T/g3.log; cat $T/head.log; head -14 $T/see.log; cat $T/gait.log
