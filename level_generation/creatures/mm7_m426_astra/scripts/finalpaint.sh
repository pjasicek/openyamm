#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$heavy" 4 python3 "$s/prepare.py" body
"$heavy" 4 python3 "$s/pigment.py"
"$heavy" 4 python3 "$s/close4.py"
"$heavy" 4 python3 "$s/export4.py"
"$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/materials.py"
bash "$s/check3.sh"
