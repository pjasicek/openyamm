#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for level in 2 3; do
    for attempt in 1 2 3 4 5; do
        "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/contacts5.py" -- "$level"
        if ! grep -q '"pairs": \[\[' "$p/review/s6/contacts$level.json"; then break; fi
        test "$attempt" -lt 5
        "$heavy" 4 python3 "$s/repair6.py" "$level"
    done
done
