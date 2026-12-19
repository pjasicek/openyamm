#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$s/../../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
if [[ $# == 0 ]]; then
    set -- Standing Walking Attack Cast Fidget
fi
for role in "$@"; do
    "$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$p/../claude_shared/look_check.py" -- "${LOOK_SOURCE:-$p/export/mm6_sor1_astra.glb}" "$p/review/s4/look_$role.png" \
        --clip "$role" --neck "Bip01 Neck" --head "Bip01 Head" --size 256 --turns '0,0;60,0;-60,0;0,35;0,-35;60,35;-60,35;60,-35;-60,-35;15,15;-15,15;15,-5' > "$p/work/look4_$role.log" 2>&1
    tail -1 "$p/work/look4_$role.log"
done
