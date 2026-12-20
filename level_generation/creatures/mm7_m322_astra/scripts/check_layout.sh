#!/usr/bin/env bash
# Preflight only. No paid calls and no changes after the freeze.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
R="$(realpath "$P/../../..")"
"$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" level_generation/creatures/mm7_m322_astra/scripts/upload.py
python3 -B "$S/uv_check.py" before
"$P/../claude_shared/sparrow_venv/py/bin/python" -B "$S/overlap.py"
python3 -B "$S/textured.py"
