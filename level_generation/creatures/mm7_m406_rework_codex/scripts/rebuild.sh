#!/usr/bin/env bash
set -eu
p=level_generation/creatures/mm7_m406_rework_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$p/scripts/fit.py" > "$p/work/fit.log"
python3 "$p/scripts/roles.py"
level_generation/creatures/claude_shared/gltf_venv/bin/python "$p/scripts/clips_mm9.py" "$p/work/fitted.glb" "$p/work/clips.glb" "$p/work/roles.json" "$p/work/clips.json" > "$p/work/clips.log"
python3 "$p/scripts/paint.py" > "$p/work/paint.log"
python3 "$p/scripts/garment.py"
python3 "$p/scripts/finish.py" > "$p/work/finish.log"
bash "$p/scripts/lods.sh"
bash "$p/scripts/gates.sh"
