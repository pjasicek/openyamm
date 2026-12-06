#!/usr/bin/env bash
set -euo pipefail
# Produce the final desktop and editable exports from the same fitted and audited body.
project=$(cd "$(dirname "$0")/.." && pwd)
python3 "$project/scripts/stage.py"
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c "import json; print(json.load(open('output/creature_3d_locks/mm6_spi1.json'))['token'])")
exec tools/run_creature_blender.sh level_generation/creatures/mm6_spi1_rework_codex/scripts/editable.py
