#!/usr/bin/env bash
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
cd "$project"
export XDG_CACHE_HOME="$project/work/tmp/cache" XDG_CONFIG_HOME="$project/work/tmp/config"
export TMPDIR="$project/work/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=4
exec ../../../output/xeen_model_remake/heavyslot.sh "$@"
