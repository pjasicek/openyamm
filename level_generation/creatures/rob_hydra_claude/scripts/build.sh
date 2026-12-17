#!/usr/bin/env bash
# rob_hydra (Rise of Baa hydras, T route) from the installed mm7_m266: tiers -> heads 4/5 -> plates -> spikes -> preview.
# add_region_shared_images.py is add_region.py grouping by image source (LOD0's two materials share one atlas image).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_hydra_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
ar=$p/scripts/add_region_shared_images.py
base=$repo/assets_source/worlds/mm7/models/mm7_m266.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_hydra.json"
python3 "$ar" "$p/work/build/1_tiers.glb" "$p/work/build/2_heads.glb" "$p/body_hydra_heads.json"
python3 "$ar" "$p/work/build/2_heads.glb" "$p/work/build/3_plates.glb" "$p/body_hydra_plates.json"
python3 "$ar" "$p/work/build/3_plates.glb" "$p/export/rob_hydra.glb" "$p/body_hydra_spikes.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_hydra.glb" "$p/work/build/preview.png" rob_hydra_a rob_hydra_b rob_hydra_c --mask
