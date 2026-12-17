#!/usr/bin/env bash
# Hydra: trial of one add_region spec on the tiered copy, with a preview (args: spec json, out stem).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_hydra_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m266.glb
mkdir -p "$p/work/build"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/t1.glb" "$p/spec_hydra.json"
python3 "$p/scripts/add_region_shared_images.py" "$p/work/build/t1.glb" "$p/work/build/$2.glb" "$1"
python3 "$xt/preview_tiers.py" "$p/work/build/$2.glb" "$p/work/build/$2.png" rob_hydra_a --mask
