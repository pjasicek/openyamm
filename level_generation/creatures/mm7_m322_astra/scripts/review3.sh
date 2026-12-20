#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
R="$(realpath "$S/../../../..")"
python3 -B "$S/palette.py"
python3 -B "$S/texture_export.py"
python3 -B "$S/uv_check.py" after
"$R/tools/heavy.sh" 4 python3 -B "$S/proof.py" "$@"
