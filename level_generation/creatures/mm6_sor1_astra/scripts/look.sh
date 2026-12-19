#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$s/../../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
if [[ $# == 0 ]]; then
    set -- Standing Walking Jog Attack Strike Cast Hit Fidget Death Dead
fi
for role in "$@"; do
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$p/../claude_shared/look_check.py" -- "$p/work/s2/check.glb" "$p/review/s2/look_$role.png" \
        --clip "$role" --neck "Bip01 Neck" --head "Bip01 Head" --size 320 > "$p/work/s2/look_$role.log" 2>&1
    tail -1 "$p/work/s2/look_$role.log"
done
