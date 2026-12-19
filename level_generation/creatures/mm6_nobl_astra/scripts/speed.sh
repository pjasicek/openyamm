#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$heavy" 4 python3 -B "$p/review/inputs/lead_jumps.py" "$p/work/candidate.glb" Attack Hit Death > "$p/review/lead_s2b_jumps.txt"
"$heavy" 4 python3 -B "$p/scripts/speed_gate.py"
