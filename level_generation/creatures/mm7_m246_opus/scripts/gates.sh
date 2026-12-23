#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# clips.py, then gate.py on every clip in parallel; output in work/logs/gate.txt
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs; PY=$D/../../claude_shared/gltf_venv/bin/python; $PY $D/clips.py > $L/clips.log 2>&1 || { tail -n 3 $L/clips.log; exit 1; }
$PY $D/settle.py > $L/settle.log 2>&1 || { tail -n 3 $L/settle.log; exit 1; }
for c in Attack Standing Walking Jog Sprint Hit Hit2 Look Fidget Aware Death Dead; do $PY $D/gate.py $c > $L/g_$c.txt & done; wait
for c in Attack Standing Walking Jog Sprint Hit Hit2 Look Fidget Aware Death Dead; do sed 's/np.str_//g' $L/g_$c.txt; done > $L/gate.txt; cat $L/gate.txt
