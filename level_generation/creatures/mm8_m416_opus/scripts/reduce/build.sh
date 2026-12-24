#!/usr/bin/env bash
# build.sh <name> <cap LOD1> <cap LOD2> <cap LOD3>: the far levels of scripts/final.sh with the budgets of work/reduce/<name>/budget.json -> work/reduce/<name>/body.glb. LOD0 is the frozen work/lod0.glb, nothing outside work/reduce/<name> is written.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m416_opus; O=$R/level_generation/creatures/opus_wave; W=$P/work/reduce/$1; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4
export LOD_BUDGET="$(cat $W/budget.json)" LOD_CAP="{\"LOD1\":$2,\"LOD2\":$3,\"LOD3\":$4}"
$O/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lods.py -- $P/work/lod0.glb $W/lods.glb > $W/lods.log 2>&1 || { grep -E "Error|error" $W/lods.log; exit 1; }
grep "^LOD triangles" $W/lods.log
python3 -B $P/scripts/lod_variants.py $W/lods.glb; python3 -B $P/scripts/far_normals.py $W/lods.glb > $W/normals.log
$O/heavy3.sh 8 $R/level_generation/creatures/lod_repair_claude/venv/bin/python -u -B $P/scripts/far_maps.py $W/lods.glb $W/baked.glb > $W/far.log 2>&1 || { tail -5 $W/far.log; exit 1; }
grep -E "% used|BAKED" $W/far.log
j=(); for l in LOD0 LOD1 LOD2 LOD3; do $O/heavy3.sh 3 timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $W/baked.glb find $l 2>&1 | grep FIND & j+=($!); done; for x in ${j[@]}; do wait $x; done
python3 -B $P/scripts/cover.py -- $W/baked.glb $W/body.glb; python3 -B $O/check_glb.py $W/body.glb | grep -v Shadow | tail -7
