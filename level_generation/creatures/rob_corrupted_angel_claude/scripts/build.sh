#!/usr/bin/env bash
# rob_corrupted_angel (Rise of Baa Corrupted Angel, T route, one skin) from the installed mm7_m150:
# tiers (skirt) -> wings -> armour -> hair and beard -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_corrupted_angel_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m150.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_corrupted_angel.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_wings.glb" "$p/body_angel_wings.json" \
  --mask-preview "$p/work/build/mask_wings"
python3 "$xt/add_region.py" "$p/work/build/2_wings.glb" "$p/work/build/3_armour.glb" "$p/body_angel_armour.json" \
  --mask-preview "$p/work/build/mask_armour"
python3 "$xt/add_region.py" "$p/work/build/3_armour.glb" "$p/export/rob_corrupted_angel.glb" "$p/body_angel_hair.json" \
  --mask-preview "$p/work/build/mask_hair"
python3 "$xt/preview_tiers.py" "$p/export/rob_corrupted_angel.glb" "$p/work/build/preview.png" rob_corrupted_angel_a --mask
