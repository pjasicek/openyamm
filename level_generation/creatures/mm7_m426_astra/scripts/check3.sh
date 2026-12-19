#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/static.py" -- paint
"$heavy" 4 python3 "$s/uv_check.py" after
"$heavy" 4 python3 "$s/border.py"
"$heavy" 4 python3 "$s/values.py"
"$heavy" 4 python3 "$s/evidence.py"
