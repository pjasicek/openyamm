#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
R="$(realpath "$P/../../..")"
mkdir -p "$P/review/s6"
"$R/tools/heavy.sh" 8 "$(dirname "$P")/lod_repair_claude/venv/bin/python" -B "$S/lip.py"
"$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" \
    "level_generation/creatures/mm7_m322_astra/scripts/materials.py"
"$R/tools/heavy.sh" 6 python3 -B "$S/sheets6.py"
"$R/tools/heavy.sh" 8 python3 -B "$S/viewer.py" --s6
