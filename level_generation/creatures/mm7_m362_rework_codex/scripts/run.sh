#!/usr/bin/env bash
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
cd "$proj"
export TMPDIR="$proj/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
cap=$1
shift
exec 9>"$proj/work/heavy.lock"
flock 9
exec ../../../output/xeen_model_remake/heavyslot.sh "$cap" "$@"
