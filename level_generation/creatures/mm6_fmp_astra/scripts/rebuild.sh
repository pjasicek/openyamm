#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$s/../work" "$s/../review"
run_blender() {
    "$root/tools/heavy.sh" 16 timeout 600 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$1.py" -- "${@:2}"
}
if [[ ${1:-} == stage3 ]]; then
    exec bash "$s/stage3.sh" "${@:2}"
fi
if [[ ${1:-} == stage4c ]]; then
    exec bash "$s/stage4c.sh" "${@:2}"
fi
if [[ ${1:-} == stage4 ]]; then
    exec bash "$s/stage4.sh" "${@:2}"
fi
if [[ $# -gt 0 ]]; then
    run_blender "$@"
    exit
fi
python3 -B "$s/inputs.py"
run_blender mixamo
python3 -B "$s/audition.py"
run_blender stage1
run_blender review full 06 07 08 09 10
run_blender review full 00 01 02 03 04 details open
run_blender review full trial
python3 -B "$s/gate.py"
bash "$s/stage2.sh"
bash "$s/stage3.sh"
bash "$s/stage4.sh" build reduce publish check review
