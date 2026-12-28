#!/usr/bin/env bash
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
export RAYON_NUM_THREADS=4
for target in "$@"; do
    script=atlas
    if [ "$target" = detail ]; then script=detail; fi
    timeout 540 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$S/$script.py" -- "$target" > "$P/work/tmp/$target.log" 2>&1 || { tail -16 "$P/work/tmp/$target.log"; exit 1; }
done
