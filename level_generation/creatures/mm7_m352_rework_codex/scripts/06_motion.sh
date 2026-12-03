#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
../claude_shared/gltf_venv/bin/python -W ignore scripts/clips_mm9.py work/05_body.glb work/06_clips.glb scripts/roles.json work/06_clips.json
python3 ../claude_shared/floor/floor_fix.py work/06_clips.glb work/06_floor.glb --ground-loop Standing --ground-loop Walking --ground-loop Fidget --ground-loop Hit --ground-loop Jog --ground-death Death Dead > work/06_floor.log
