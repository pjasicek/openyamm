#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
export TMPDIR="$project/work/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); assert j["owner"]=="a15-flying-eye-20261202"; print(j["token"])' "$repo/output/creature_3d_locks/mm6_bh.json")
exec "$repo/output/xeen_model_remake/heavyslot.sh" "$1" python3 "$repo/tools/creature_workspace.py" run --project "$project" -- bash -c 'cd "$1"; shift; exec "$@"' bash "$project" "${@:2}"
