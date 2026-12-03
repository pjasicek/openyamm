#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
P=$PWD
R=$(cd ../../.. && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR="$P/work/tmp"
exec "$R/output/xeen_model_remake/heavyslot.sh" "$@"
