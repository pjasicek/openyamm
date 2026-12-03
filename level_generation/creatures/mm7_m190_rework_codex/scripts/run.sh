#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR="$p/work/tmp"
cd "$repo"
if [[ $1 == blender ]]; then
    shift
    token=$(python3 -c 'import json;print(json.load(open("output/creature_3d_locks/mm7_m190.json"))["token"])')
    exec output/xeen_model_remake/heavyslot.sh 16 tools/run_creature_blender.sh --token "$token" "${p#"$repo"/}/scripts/$1"
fi
exec output/xeen_model_remake/heavyslot.sh "$@"
