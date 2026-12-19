#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
blender_stage() {
    "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/$1.py"
}
python_stage() {
    "$heavy" 4 python3 "$s/$1.py"
}
if [[ ${1:-} != pose && ${1:-} != sheets ]]; then
    "$heavy" 4 g++ -O3 -shared -fPIC "$s/clay.cpp" -o "$p/work/clay.so"
    blender_stage shape2
fi
if [[ ${1:-} == sculpt ]]; then exit 0; fi
if [[ ${1:-} != sheets ]]; then
    python_stage trials
    blender_stage evaluate
fi
if [[ $# == 0 || $1 == sheets ]]; then
    python_stage review
    python_stage studies
    python_stage studies_1b
    python_stage company
    python_stage gate
    python_stage audit_shape
    python_stage shape_sheet
fi
