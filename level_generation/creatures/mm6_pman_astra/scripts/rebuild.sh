#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$s/../work" "$s/../review"
run_blender() {
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$1.py" -- "${@:2}"
}
if [[ $# -gt 0 ]]; then
    run_blender "$@"
    exit
fi
python3 -B "$s/inputs.py"
python3 -B "$s/audition.py"
run_blender stage1
for group in "00 01 02" "03 04" "06 07" "08 09 10 collar" open grip trial; do
    run_blender review full $group
done
python3 -B "$s/gate.py"
