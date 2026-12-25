#!/usr/bin/env bash
# c_paint.sh [project [set ...] | merge | compose]: paint -> maps (work/maps) from that step on. On this PC through heavy3.sh. Logs work/logs/.
P=$(dirname "$(dirname "$(readlink -f "$0")")"); S=$P/scripts; L=$P/work/logs; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4; A=${1:-project}; shift; set -o pipefail
if [ "$A" = project ]; then $PY $S/project.py "$@" 2>&1 | tee $L/project.log || exit 1; A=merge; fi
if [ "$A" = merge ]; then for w in ${SETS:-Body Head}; do $PY $S/merge.py $w 2>&1 | tee $L/merge_$w.log || exit 1; done; fi
$PY $S/compose.py 2>&1 | tee $L/compose.log || exit 1
[ -e $P/work/maps/dwa1_head_basecolor.png ] || exit 0
$PY $S/axe_glb.py > $L/axe_glb.log 2>&1 || exit 1
$PY $S/export.py > $L/export.log 2>&1 || { tail -5 $L/export.log; exit 1; }; tail -1 $L/export.log
python3 -B $P/../claude_shared/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json 2>&1 | tail -2
python3 -B $P/../claude_shared/tier_textures.py $P/work/maps/dwa1_basecolor.png $P/work/maps/dwa1_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier_dwa1 0 2>&1 | tail -1
