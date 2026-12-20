#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
r=$(realpath "$s/../../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
render() { "$r/tools/heavy.sh" 8 python3 "$s/$1.py" "${@:2}"; }
render plates5 score
render reduction/compare_ladder
render plates5
