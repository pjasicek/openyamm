#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
preview="$p/work/m426_astra_preview.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/wrist.py" -- "$preview" "$p/review/s3/wrist.csv" "$p/work/m426_astra_rig.blend" | tee "$p/review/s3/wrist.txt"
"$heavy" 4 python3 "$s/audit2.py"
"$heavy" 4 python3 "$p/../claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m426.glb \
    --candidate "$preview" --set walking=Walking --set run=Jog --set stride_length=1.266667 --set run_stride_length=2.026667 | tee "$p/review/s3/gait.txt"
