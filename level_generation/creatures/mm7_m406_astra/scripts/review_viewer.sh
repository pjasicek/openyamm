#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$p/../../../tools/heavy.sh" 8 python3 -B "$p/scripts/viewer.py" "$@"
"$p/../../../tools/heavy.sh" 4 env TMPDIR=/tmp python3 -B "$p/scripts/check_viewer.py" "$@"
