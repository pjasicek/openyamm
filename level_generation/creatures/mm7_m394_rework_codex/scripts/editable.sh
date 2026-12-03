#!/usr/bin/env bash
set -euo pipefail
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c "import json; print(json.load(open('output/creature_3d_locks/mm7_m394.json'))['token'])")
exec tools/run_creature_blender.sh level_generation/creatures/mm7_m394_rework_codex/scripts/editable.py
