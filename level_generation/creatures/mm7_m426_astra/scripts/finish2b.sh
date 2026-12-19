#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$heavy" 4 python3 "$p/review/inputs/lead_pose_probe.py" "$p/work/m426_astra_preview.glb" | tee "$p/review/s3/lead_pose.txt"
"$heavy" 4 python3 "$s/audit2b.py"
"$heavy" 4 python3 "$s/fixes.py"
