#!/usr/bin/env bash
# Lane L8: install the Plague Zombie (rob_zombie tier C as its own model, coordinator 2026-12-10: "install as tier C of
# rob_zombie (or a separate rob_plague_zombie ...)") and its pickaxe attachment, then the engine's actor-model
# validation. Run through heavyslot.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
t=$repo/level_generation/creatures/rob_zombie_claude/tier_c/export
for f in rob_plague_zombie rob_plague_zombie_pickaxe; do
  echo "== install $f"
  python3 "$repo/tools/install_model.py" "$t/$f.glb" --engine
done
sha256sum "$t/rob_plague_zombie.glb" "$repo/assets_source/engine/models/rob_plague_zombie.glb" \
  "$t/rob_plague_zombie_pickaxe.glb" "$repo/assets_source/engine/models/rob_plague_zombie_pickaxe.glb"
