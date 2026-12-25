#!/usr/bin/env bash
# far.sh [level ...]: far levels and shadows (lods.py), then the inner sides of every level -> export/mm7_m410.glb. Each part takes its own heavy slot.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; S=$P/scripts; L=$P/work/logs; W=$P/work/lod; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; export OPENBLAS_NUM_THREADS=2
GB=16 LOD_OUT=$W/unlined.glb bash $S/any.sh $PY $S/lods.py "$@" > $L/lods.log 2>&1 || { tail -n 5 $L/lods.log; exit 1; }
[[ ${KEEP_LINING:-} ]] || { for l in LOD0 LOD1 LOD2 LOD3; do GB=4 bash $S/any.sh /snap/bin/blender --background --factory-startup --threads 2 --python-exit-code 1 --python $S/lining.py -- $W/unlined.glb $l $W/lining_$l.json > $L/lining_$l.log 2>&1 & done; for l in LOD1 LOD2 LOD3; do GB=4 bash $S/any.sh $PY $S/reduce/sky.py ${l#LOD} bare=$W/unlined.glb backs=$W/lining_all_$l.json > $L/sky_$l.log 2>&1 & done; wait; grep -h "^LINING\|Error" $L/lining_LOD?.log; }      # KEEP_LINING=1: only colours changed, the same faces
$PY $S/add_lining.py $W/unlined.glb $P/export/mm7_m410.glb
