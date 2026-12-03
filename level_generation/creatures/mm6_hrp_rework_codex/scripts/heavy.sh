#!/usr/bin/env bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
export TMPDIR="$project/work/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
exec "$repo/output/xeen_model_remake/heavyslot.sh" "$@"
