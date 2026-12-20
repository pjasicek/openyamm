#!/bin/bash
# Keep the signed-off S4 meshes, clips and UVs. Rebuild only the maps and the delivery copies.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for step in finish4b spread4b means4b export4b; do
    "$r/tools/heavy.sh" 8 python3 "$s/$step.py"
done
bash "$s/step.sh" materials4 s4b > "$p/work/s4b/master.log" 2>&1
bash "$s/review_viewer.sh" s4b
