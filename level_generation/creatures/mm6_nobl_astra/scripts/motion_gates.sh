#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$p/../../../tools/heavy.sh" 4 python3 -B "$p/scripts/retention.py"
bash "$p/scripts/speed.sh"
bash "$p/scripts/gait.sh"
bash "$p/scripts/verify.sh"
