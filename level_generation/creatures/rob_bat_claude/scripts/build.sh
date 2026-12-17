#!/usr/bin/env bash
# rob_bat (Rise of Baa bats, T route) from the installed mm6_bat: tiers -> preview. The cook.yml goes with the GLB.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_bat_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm6/models/mm6_bat.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/export/rob_bat.glb" "$p/spec_bat.json"
cp "$repo/assets_source/worlds/mm6/models/mm6_bat.cook.yml" "$p/export/rob_bat.cook.yml"
python3 "$xt/preview_tiers.py" "$p/export/rob_bat.glb" "$p/work/build/preview.png" rob_bat_a rob_bat_b rob_bat_c --mask
