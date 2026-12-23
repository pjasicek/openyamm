#!/usr/bin/env bash
# m620_variant.sh <name> : LOD2-3 of work/lod0.glb with the budgets of scripts/reduce/<name>.json (key "cap": triangles with the turned copies) -> work/reduce/v/<name>/cand.glb. The chain of far_round.sh with the strap repair (hem, gap_faces, far_cover).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m620_opus; O=$R/level_generation/creatures/opus_wave; V=$P/work/reduce/v/$1; J=$P/scripts/reduce/$1.json; export TMPDIR=$P/work/tmp; mkdir -p $V
export LOD_BUDGET=$(python3 -c "import json;d=json.load(open('$J'));d.pop('cap');print(json.dumps(d))") LOD_CAP=$(python3 -c "import json;print(json.dumps(json.load(open('$J'))['cap']))") GAPS=$V
$O/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lods.py -- $P/work/lod0.glb $V/lods.glb > $V/lods.log 2>&1 || { grep -E "rror" $V/lods.log; exit 1; }; grep -E "^LOD" $V/lods.log
python3 -B $P/scripts/lod_variants.py $V/lods.glb > /dev/null
OPENBLAS_NUM_THREADS=4 $O/heavy3.sh 8 $R/level_generation/creatures/lod_repair_claude/venv/bin/python -u -B $P/scripts/far_maps.py $V/lods.glb $V/baked.glb > $V/far.log 2>&1 || { tail -5 $V/far.log; exit 1; }
$O/heavy3.sh 6 bash -c "for l in LOD2 LOD3; do timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $V/baked.glb find \$l 2>&1 | grep FIND & done; wait"
OPENBLAS_NUM_THREADS=1 python3 -B $P/scripts/gap_faces.py $V/baked.glb $V/baked.glb LOD2,LOD3 $V $V/lods.glb > $V/gaps.log
python3 -B $P/scripts/far_cover.py $V/baked.glb $P/work/lod_installed/baked.glb; python3 -B $P/scripts/cover.py -- $V/baked.glb $V/cand.glb | grep -v hadow | cut -c1-200
OPENBLAS_NUM_THREADS=1 python3 -B $P/scripts/gap_faces.py $V/cand.glb $V/cand.glb LOD2,LOD3 $V/ $V/lods.glb | grep -E "==|SHOULDER" | cut -c1-300
