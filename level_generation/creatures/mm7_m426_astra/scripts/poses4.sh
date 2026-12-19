#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [ "$#" = 0 ]; then
 "$heavy" 4 python3 "$s/preview.py" Standing Walking Jog Attack Cast Hit Death Dead Fidget
else
 "$heavy" 4 python3 "$s/preview.py" "$@"
fi
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/contact2.py" -- "$@"
