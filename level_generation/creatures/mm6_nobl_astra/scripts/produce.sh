#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$heavy" 4 python3 -B "$p/scripts/motion.py" Standing Walking Walk2 Jog Running Sprint Attack Hit Death Dead Fidget
"$heavy" 4 python3 -B "$p/scripts/candidate.py"
