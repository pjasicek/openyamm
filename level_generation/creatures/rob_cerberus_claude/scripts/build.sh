#!/usr/bin/env bash
# rob_cerberus (Rise of Baa hell hounds, T route) from Hesper's hh_cerberus: tier -> bone channel -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_cerberus_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/hesper/models/hh_cerberus.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_cerberus.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/export/rob_cerberus.glb" "$p/body_cerberus_bone.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_cerberus.glb" "$p/work/build/preview.png" rob_cerberus_a cerberus --mask
