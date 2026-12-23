#!/usr/bin/env bash
# far.sh <name> [plan.json]: LOD2 and LOD3 again with the budgets of plan.json -> work/reduce/<name>/cand.glb, the same steps as lods.sh and stance.sh (build, unwrap, textures, lining, tuck, clips and hip weights), without
# the Blender audit. Without a plan the result has to be the installed file, byte for byte (checked 23 December).
set -euo pipefail; D=$(dirname "$(realpath "$0")"); P=$(realpath $D/../..); O=$P/work/reduce/$1; F=$P/../lod_repair_claude; V=$F/venv/bin/python; PY=$P/../claude_shared/gltf_venv/bin/python; mkdir -p $O; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=3 LOD_CURVATURE_WEIGHT=0 LOD_CURVATURE_LEVELS=2
[[ ${2:-} ]] && { export FAR_PLAN=$(realpath $2); [[ $FAR_PLAN == $O/plan.json ]] || cp $FAR_PLAN $O/plan.json; }
S=${SOURCE:-$P/work/lod/lods.glb}
trap 'tail -5 $O/log.txt >&3' ERR; exec 3>&1 > $O/log.txt 2>&1
$V $D/build_far.py $S M246 $O/built.glb 2:0.22,3:0.1; $V $F/scripts/unwrap_lods.py $O/built.glb M246 $O/bake 2:${SIZE2:-512},3:${SIZE3:-256}; $V $P/scripts/transfer_far.py $O/built.glb M246 $O/bake; $V $F/scripts/apply_bake.py $O/built.glb M246 $O/bake $O/baked.glb 2,3
$PY ${LINE:-$P/scripts/line.py} $O/baked.glb $O/lined.glb; $PY $P/scripts/tuck.py $O/lined.glb $O/tucked.glb; flock $P/work/reduce/stance.lock $PY $P/scripts/stance_glb.py $O/tucked.glb $O/cand.glb
exec >&3 2>&1
grep "BUDGETS\|lining\|BUILT" $O/log.txt | cut -c1-200; sha256sum $O/cand.glb
