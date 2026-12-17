#!/usr/bin/env bash
# rob_drake (Rise of Baa drakes, T route) from the installed mm8_m560: tiers -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_drake_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm8/models/mm8_m560.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/export/rob_drake.glb" "$p/spec_drake.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_drake.glb" "$p/work/build/preview.png" rob_drake_a rob_drake_b rob_drake_c --mask
