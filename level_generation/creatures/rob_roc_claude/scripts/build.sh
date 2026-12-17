#!/usr/bin/env bash
# rob_roc (Rise of Baa rocs, T route) from the installed mm7_m390: tiers -> coverts (ch 2) -> beak (ch 3) -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_roc_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m390.glb
b=$p/work/build
mkdir -p "$b" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$b/1_tiers.glb" "$p/spec_roc.json"
python3 "$xt/add_region.py" "$b/1_tiers.glb" "$b/2_coverts.glb" "$p/body_roc_coverts.json"
python3 "$xt/add_region.py" "$b/2_coverts.glb" "$p/export/rob_roc.glb" "$p/body_roc_beak.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_roc.glb" "$b/preview.png" rob_roc_a rob_roc_b rob_roc_c --mask
