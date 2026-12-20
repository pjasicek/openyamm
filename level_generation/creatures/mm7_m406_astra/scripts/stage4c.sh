#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$r/tools/heavy.sh" 8 python3 "$s/eyes4c.py"
"$r/tools/heavy.sh" 8 python3 "$s/export4b.py" s4c
bash "$s/step.sh" materials4 s4c > "$p/work/s4c/master.log" 2>&1
bash "$s/step.sh" reimport s4c > "$p/work/s4c/reimport.log" 2>&1
bash "$s/review_viewer.sh" s4c
