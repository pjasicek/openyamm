#!/usr/bin/env bash
# rob_griffin (Rise of Baa griffins, T route) from the installed mm7_m258: tiers -> head channel -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_griffin_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m258.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_griffin.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/export/rob_griffin.glb" "$p/body_griffin_head.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_griffin.glb" "$p/work/build/preview.png" rob_griffin_a rob_griffin_b rob_griffin_c --mask
