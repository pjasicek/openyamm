#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for action in plan finish; do
    args=(library)
    if [ "$action" = finish ]; then args=(library bake); fi
    "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/surface5.py" -- "${args[@]}"
    "$heavy" 4 python3 "$s/patch5.py" "$action" library
done

for id in head2 head3 body2 body3 wand2 wand3; do
    mv "$p/work/${id}_maps.npz" "$p/work/${id}_library.npz"
done
