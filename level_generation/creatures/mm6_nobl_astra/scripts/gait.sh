#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
c="$p/../claude_shared"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$p/../../../tools/heavy.sh" 4 python3 -B "$c/postprocess/gait_gate.py" --world mm6 --model mm6_nobl.glb \
    --candidate "${1:-$p/work/candidate.glb}" --set walking=Walk2 --set run=Jog --set sprint=Sprint \
    --set stride_length=1.75 --set run_stride_length=2.8 --set sprint_stride_length=4.1 | tee "${2:-$p/review/gait.txt}"
