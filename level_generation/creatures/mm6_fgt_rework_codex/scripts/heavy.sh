#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$project/../../.." && pwd)
export TMPDIR="$project/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
export PATH="$project/work/bin:$PATH"
cd "$repo"
exec output/xeen_model_remake/heavyslot.sh "$@"
