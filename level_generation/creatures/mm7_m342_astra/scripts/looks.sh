#!/usr/bin/env bash
set -euo pipefail
p="$(dirname "$(dirname "$(realpath "$0")")")"
root="$(realpath "$p/../../..")"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
for look in aa ab ac ba bb bc ca cb cc; do
    "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender --background --factory-startup --threads 4 \
        --python-exit-code 1 --python "$p/../claude_shared/look_check.py" -- \
        "$p/review/viewer/m342_${look}_lod0.glb" "$p/review/s3/look_$look.png" --neck 'FHP Neck' \
        --head 'FHP Head' --clip Standing --turns '0,0;45,0;-45,0;45,-20;-45,20;0,20' --size 280 --cols 3 \
        > "$p/work/s4/look_$look.log" 2>&1
    echo "$look"
done
