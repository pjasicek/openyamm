#!/usr/bin/env bash
# Replay the unrigged model, disposable tests and review. All outputs live in this project.
set -euo pipefail

project=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$project/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1

run_blender() {
    local script=$1
    shift
    "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$project/scripts/$script.py" -- "$@"
}

"$heavy" 4 python3 -B "$project/scripts/inputs.py"
run_blender staff
run_blender stage1 photo probe
run_blender verify
run_blender photos full 00 01 02 03 04 06 07 08 09 10
run_blender photos full open grip
run_blender photos full trial
run_blender photos full compare
"$heavy" 4 python3 -B "$project/scripts/gate.py"
