#!/usr/bin/env bash
# belly.sh [shape|paint]: the belly of the plate after the first install (six muscles, a smooth field below), from work/belly/base/ and the first paint. shape: detailed plate, game mesh, bakes; paint: colours, maps, LOD0. The far levels: lods.py.
set -euo pipefail; P=$(dirname "$(dirname "$(realpath "$0")")"); S=$P/scripts; L=$P/work/logs; export TMPDIR=$P/work/tmp; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; b() { /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$S/$1" -- "${@:2}" > $L/belly_${1%.py}.log 2>&1 || { tail -12 $L/belly_${1%.py}.log; exit 1; }; }
if [[ ${1:-shape} == shape ]]; then
  b cuirass.py belly/cuirass; b belly_low.py; grep "moved\|rule\|smallest" $L/belly_belly_low.log; b belly_bake.py
fi
$PY $S/belly_maps.py
[[ -s $P/references_repaint/belly/plate_front.png ]] || { echo "paint missing: PAINT_OUT=work/belly/paint VIEWS='front left right' repaint_views.py plate, then codex_belly.sh"; exit 1; }
PAINT_OUT=$P/work/belly/paint PAINT_IN=$P/references_repaint/belly $PY $S/project.py plate; $PY $S/belly_paint.py; bash $S/build.sh compose > $L/belly_build.log; tail -1 $L/belly_build.log; $PY $S/belly_outside.py $P/review/D_outside.png | grep -v "head\|eye"
