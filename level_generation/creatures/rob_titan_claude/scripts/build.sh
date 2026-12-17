#!/usr/bin/env bash
# rob_titan (Rise of Baa titans, T route) from the installed mm7_m414:
# tiers (skirt and bracers, crest) -> chest and greaves split -> skin -> preview. The sword is a separate attachment
# (scripts/build_sword.sh).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_titan_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m414.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_titan.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_chest.glb" "$p/body_titan_chest.json"
python3 "$xt/add_region.py" "$p/work/build/2_chest.glb" "$p/export/rob_titan.glb" "$p/body_titan_skin.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_titan.glb" "$p/work/build/preview.png" rob_titan_a rob_titan_b rob_titan_c --mask
