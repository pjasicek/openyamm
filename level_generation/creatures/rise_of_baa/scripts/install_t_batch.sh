#!/usr/bin/env bash
# Lane L8: install the approved T families into the engine (user 2026-12-10: "Approve, install T families").
# rob_bat's cook sidecar (back_faces: keep) goes beside the engine source first: install_model.py copies only the GLB,
# and cook_models.py reads <source>.cook.yml.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
cp "$c/rob_bat_claude/export/rob_bat.cook.yml" "$repo/assets_source/engine/models/rob_bat.cook.yml"
for f in "$@"; do
  echo "== install rob_$f"
  python3 "$repo/tools/install_model.py" "$c/rob_${f}_claude/export/rob_${f}.glb" --engine
done
