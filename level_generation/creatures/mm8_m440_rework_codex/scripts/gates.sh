#!/usr/bin/env bash
set -eu
project=level_generation/creatures/mm8_m440_rework_codex
export CREATURE_3D_TOKEN="$(python3 -c 'import json;print(json.load(open("output/creature_3d_locks/mm8_m440.json"))["token"])')"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$PWD/$project/work/tmp"
mktemp() {
  if [[ "${1:-}" == /tmp/openyamm-creature-blender-XXXXXXXX.log ]]; then
    command mktemp "$TMPDIR/openyamm-creature-blender-XXXXXXXX.log"
  else
    command mktemp "$@"
  fi
}
export -f mktemp
if [[ "${1:-}" == --lod-in-slot ]]; then
    export LOD_RENDER_CULL=1
    exec tools/run_creature_blender.sh "$project/scripts/shared_lods.py" "$PWD/$project/work/lod-check" before,candidate
fi
if [[ "${1:-}" != --in-slot ]]; then
    exec output/xeen_model_remake/heavyslot.sh 16 bash "$project/scripts/gates.sh" --in-slot
fi
exec tools/run_creature_blender.sh "$project/scripts/shared_gates.py" "$PWD/$project/export/mm8_m440.glb" --config "$PWD/$project/gates.json" --out "$PWD/$project/review/gates"
