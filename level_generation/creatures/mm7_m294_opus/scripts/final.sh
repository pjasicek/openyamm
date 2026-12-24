#!/usr/bin/env bash
# Whole chain after an edit of paint.json, own_paint.py, clips or weights: maps, LOD0, LOD1-3, far maps, open faces covered -> export/mm7_m294.glb. final.sh [nomaps|skip]   (skip: work/lod0.glb is up to date)
# KEEP=1: only textures changed: the reduced shapes and the open faces found last time (work/lod/baked.glb.LOD*.json) stay.
# FIND=1 with KEEP=1: search the open faces again all the same.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; O=$R/level_generation/creatures/opus_wave; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; mkdir -p $P/work/lod $P/export
[[ ${1:-} == skip ]] || bash $P/scripts/build.sh "${1:-}"
if [[ ${KEEP:-} ]]; then python3 -B $P/scripts/new_maps.py $P/work/lod/lods.glb $P/work/lod0.glb; else
$O/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb > $P/work/logs/lods.log 2>&1 || { grep -E "Error|error" $P/work/logs/lods.log; exit 1; }; grep "^LOD" $P/work/logs/lods.log
python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb
$P/py lod_normals.py $P/work/lod/lods.glb
fi
$O/heavy3.sh 8 $R/level_generation/creatures/lod_repair_claude/venv/bin/python -u -B $P/scripts/far_maps.py $P/work/lod/lods.glb $P/work/lod/baked.glb > $P/work/logs/far.log 2>&1 || { tail -5 $P/work/logs/far.log; exit 1; }; grep -E "^LOD|BAKED|FACE" $P/work/logs/far.log
[[ ${STOP:-} != baked ]] || exit 0
find_() { $O/on_server.sh timeout 1700 blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $P/work/lod/baked.glb find $1 2>&1 | grep FIND || $O/heavy3.sh 3 timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $P/work/lod/baked.glb find $1 2>&1 | grep FIND; }
j=(); [[ ${KEEP:-} && ! ${FIND:-} ]] || { for l in LOD0 LOD1 LOD2 LOD3; do find_ $l & j+=($!); done; for x in ${j[@]}; do wait $x; done; }
python3 -B $P/scripts/cover.py -- $P/work/lod/baked.glb $P/export/mm7_m294.glb; python3 -B $O/check_glb.py $P/export/mm7_m294.glb | grep -v Shadow
