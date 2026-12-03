#!/usr/bin/env bash
set -euo pipefail
p=level_generation/creatures/mm7_m246_rework_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$p/scripts/fit.py"
python3 "$p/scripts/weapon.py" after
python3 level_generation/creatures/claude_shared/motion_audit.py "$p/export/mm7_m246.glb" --out "$p/review/after"
python3 level_generation/creatures/claude_shared/texture_quality.py "$p/export/mm7_m246.glb" --json "$p/review/after/texture.json"
for f in "$p"/export/*.glb; do python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$f"; done
python3 "$p/scripts/viewer.py"
python3 -u "$p/scripts/stage.py" candidate
