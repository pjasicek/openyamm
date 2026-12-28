#!/usr/bin/env bash
# shape.sh [shape] [clips [name ...]]: reshape.py -> mend.py -> clips.py -> work/frozen/clips.npz -> work/tmp/q.glb (the maps as they are), to look at and to measure
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; cd $P/scripts/tex; L=$P/work/logs
if [[ ${1:-} == shape ]]; then shift; python3 -W ignore reshape.py > $L/reshape.log; python3 -W ignore mend.py go > $L/mend.log; fi
if [[ ${1:-} == clips ]]; then shift; (cd ..; python3 -W ignore clips.py "$@") > $L/clips.log 2>&1 || { tail -5 $L/clips.log; exit 1; }; fi
cp --remove-destination $P/work/clips.npz $P/work/frozen/clips.npz; $P/../claude_shared/gltf_venv/bin/python -W ignore export.py $P/work/maps $P/work/tmp/q.glb | grep -c frames
