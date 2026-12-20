#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
r=$(realpath "$s/../../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for step in export5b contact5b measure5b frames5b; do
    "$r/tools/heavy.sh" 6 python3 "$s/$step.py"
done
