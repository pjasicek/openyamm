#!/usr/bin/env bash
set -eu
project=level_generation/creatures/mm7_m406_rework_codex
export CREATURE_3D_TOKEN="$(python3 -c 'import json; d=json.load(open("output/creature_3d_locks/mm7_m406.json")); assert d["owner"]=="a3-swordsman-20261202"; print(d["token"])')"
export TMPDIR="$PWD/$project/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 RAYON_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
rc=0
output/xeen_model_remake/heavyslot.sh 16 tools/run_creature_blender.sh "$project/scripts/$1.py" > "$project/work/$1.launch" 2>&1 || rc=$?
log=$(sed -n 's/^Blender log: //p' "$project/work/$1.launch")
if [[ -f "$log" ]]; then cp "$log" "$project/work/$1.log"; tail -8 "$log"; else cat "$project/work/$1.launch"; fi
exit "$rc"
