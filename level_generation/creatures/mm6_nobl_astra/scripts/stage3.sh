#!/usr/bin/env bash
# Offline replay. Keep the approved takes, the frozen UV corners and the two paid returns.
set -euo pipefail
project=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$project/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run_local() {
    "$heavy" 4 python3 -B "$project/scripts/$1.py" "${@:2}"
}
run_local panel
run_local outline
run_local bind3
bash "$project/scripts/rebuild.sh" freeze
run_local regions
run_local palette
bash "$project/scripts/rebuild.sh" bake
run_local paint
run_local tiers
bash "$project/scripts/rebuild.sh" static paint
run_local uv_check after
run_local candidate paint
run_local audit
"$heavy" 4 g++ -O3 -std=c++20 -shared -fPIC "$project/scripts/studio.cpp" -o "$project/work/studio.so"
run_local colour_review
run_local paint_check
bash "$project/scripts/motion_gates.sh"
bash "$project/scripts/motion_media.sh"
