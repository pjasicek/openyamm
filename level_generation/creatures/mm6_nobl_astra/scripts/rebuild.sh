#!/usr/bin/env bash
set -euo pipefail
project=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$project/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run_blender() {
    local script=$1
    shift
    "$heavy" 16 timeout 500 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$project/scripts/$script.py" -- "$@"
}
if [[ ${1:-} == stage4b ]]; then
    shift
    exec bash "$project/scripts/stage4b.sh" "$@"
fi
if (($#)); then
    run_blender "$@"
    exit
fi
"$heavy" 4 python3 -B "$project/scripts/inputs.py"
"$heavy" 4 g++ -std=c++20 -O3 -fPIC -shared "$project/scripts/clay.cpp" -o "$project/work/clay.so"
run_blender stage1
run_blender sword
run_blender trial
"$heavy" 4 python3 -B "$project/scripts/review.py"
"$heavy" 4 python3 -B "$project/scripts/gate.py"
"$heavy" 4 g++ -O3 -std=c++20 -shared -fPIC "$project/scripts/pairs.cpp" -o "$project/work/pairs.so"
"$heavy" 4 python3 -B "$project/scripts/hair_check.py"
"$heavy" 4 python3 -B "$project/scripts/panel.py"
"$heavy" 4 python3 -B "$project/scripts/candidate.py"
"$heavy" 4 python3 -B "$project/scripts/presentation.py" portrait
bash "$project/scripts/verify.sh"
cp "$project/review/"{close,hands,head_pairs,lineup,sword}.png "$project/review/clay3/"
cp "$project/work/candidate.glb" "$project/work/clay3.glb"
cp "$project/work/candidate_sword.glb" "$project/work/clay3_sword.glb"
bash "$project/scripts/stage3.sh"
bash "$project/scripts/stage4.sh"
