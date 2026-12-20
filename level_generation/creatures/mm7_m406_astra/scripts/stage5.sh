#!/bin/bash
# Offline replay using the packed 4c master and the frozen input GLB.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$s
run() { "$r/tools/heavy.sh" 8 python3 "$s/$1.py" "${@:2}"; }
bash "$s/step.sh" dump5
run reduction/visibility
run sets5
for step in start stress; do
    "$r/tools/heavy.sh" 8 "$p/../claude_shared/meshlab_venv/bin/python" -IB "$s/reduction/decimate_tex.py" "$step"
done
bash "$s/probe5.sh"
bash "$s/step.sh" reduction/reduce_ladder full
bash "$s/audit5.sh"
run reduction/rest_error
run sweep5
run motion5
run joints5
bash "$s/pictures5.sh"
run export5 safe
bash "$s/step.sh" packed5
bash "$s/validate5.sh"
bash "$s/review_viewer.sh" s5
run receipt5
