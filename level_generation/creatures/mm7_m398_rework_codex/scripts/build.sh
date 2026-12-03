#!/usr/bin/env bash
set -euo pipefail
p="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$p/../../.." && pwd)"
cd "$repo"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$p/work/tmp"
mkdir -p "$TMPDIR" "$p/review/metrics" "$p/export"
export CREATURE_3D_TOKEN="${CREATURE_3D_TOKEN:-$(python3 -c 'import json;print(json.load(open("output/creature_3d_locks/mm7_m398.json"))["token"])')}"
exec output/xeen_model_remake/heavyslot.sh 4 python3 tools/creature_workspace.py run --project "$p" -- python3 "$p/scripts/plant_gaits.py"
