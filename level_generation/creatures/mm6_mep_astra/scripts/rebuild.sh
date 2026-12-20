#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$s/../work"
mkdir -p "$s/../work" "$s/../review"
raster="$s/../../mm6_pmn2_astra/scripts/clay.cpp"
if [[ ! -e "$TMPDIR/clay.so" || "$raster" -nt "$TMPDIR/clay.so" ]]; then
    g++ -O3 -shared -fPIC "$raster" -o "$TMPDIR/clay.so"
fi
py() { "$root/tools/heavy.sh" 4 python3 -B "$s/$1.py" "${@:2}"; }
blender() {
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 \
        --python-exit-code 1 --python "$s/${worker:-stage1}.py" -- "$@"
}
check() { py trials "$@"; worker=verify blender "$@"; }
if [[ $# -gt 0 ]]; then
    "$@"
    exit
fi
py inputs
py audition
blender
py gate
check
