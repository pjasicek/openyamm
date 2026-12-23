#!/usr/bin/env bash
# m464_variant.sh <name> : LOD1-3 of work/lod0.glb with the budgets of scripts/reduce/m464/<name>.json (key "cap": triangles per level with the turned copies) -> work/reduce/v/<name>/cand.glb
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m464_opus; O=$R/level_generation/creatures/opus_wave; V=$P/work/reduce/v/$1; J=$P/scripts/reduce/m464/$1.json; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; mkdir -p $V
export LOD_BUDGET=$(python3 -c "import json;d=json.load(open('$J'));d.pop('cap');print(json.dumps(d))") LOD_CAP=$(python3 -c "import json;print(json.dumps(json.load(open('$J'))['cap']))")
$O/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lods.py -- $P/work/lod0.glb $V/lods.glb > $V/lods.log 2>&1 || { grep -E "Error|error" $V/lods.log; exit 1; }; grep "^LOD tri" $V/lods.log | head -1
python3 -B $P/scripts/lod_variants.py $V/lods.glb > /dev/null; python3 -B $P/scripts/far_normals.py $V/lods.glb > /dev/null
$O/heavy3.sh 8 $R/level_generation/creatures/lod_repair_claude/venv/bin/python -u -B $P/scripts/far_maps.py $V/lods.glb $V/baked.glb > $V/far.log 2>&1 || { tail -5 $V/far.log; exit 1; }
$O/heavy3.sh 6 bash -c "for l in LOD1 LOD2 LOD3; do timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $V/baked.glb find \$l 2>&1 | grep FIND & done; wait"
python3 -B $P/scripts/cover.py -- $V/baked.glb $V/cand.glb
