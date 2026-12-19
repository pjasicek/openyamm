#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$s/../work"
mkdir -p "$s/../work" "$s/../review"
run_blender() {
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$1.py" -- "${@:2}"
}
if [[ ! -e "$s/../work/clay.so" || "$s/clay.cpp" -nt "$s/../work/clay.so" ]]; then
    g++ -O3 -shared -fPIC "$s/clay.cpp" -o "$s/../work/clay.so"
fi
if [[ $# -gt 0 ]]; then
    run_blender "$@"
    exit
fi
"$root/tools/heavy.sh" 4 python3 -B "$s/inputs.py"
run_blender stage1
run_blender seat
run_blender review full 00 01 02 03 04
run_blender review full 06 07 08 09 10
run_blender review full open grip
run_blender review full trial
run_blender review full lineup
"$root/tools/heavy.sh" 4 python3 -B "$s/gate.py"
