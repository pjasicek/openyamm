#!/bin/bash
# clips, GLB, gait gate and the attack's numbers: quick.sh [clip ...]
S=$(dirname "$(realpath "$0")"); PY=$S/../../claude_shared/gltf_venv/bin/python; T=$S/../work/tmp
$PY $S/clips.py "$@" > $T/clips.log 2>&1 || { tail -5 $T/clips.log; exit 1; }; grep -E "swivel|calm|corpse" $T/clips.log
$PY $S/clay_glb.py > $T/glb.log 2>&1 || tail -3 $T/glb.log; $PY $S/../../claude_shared/gait_gate.py $S/../export/clay.glb
for c in Walking Running Sprint; do echo $c; $PY $S/motion_numbers.py $S/../work/clips.npz $c; done
$PY $S/motion_numbers.py $S/../work/clips.npz Attack contact=.60; $PY $S/knees.py $S/../work/clips.npz Attack Hit Fidget
