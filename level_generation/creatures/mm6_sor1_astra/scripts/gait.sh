#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
p="$(realpath "$s/..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
"$root/tools/heavy.sh" 6 python3 -B "$p/../claude_shared/postprocess/gait_gate.py" --world mm6 \
    --model mm6_sor1.glb --candidate "$p/work/s2/check.glb" --set walking=Walking --set run=Jog \
    --set stride_length=1.560 --set run_stride_length=2.280 > "$p/review/s2/gait.txt"
tail -2 "$p/review/s2/gait.txt"
