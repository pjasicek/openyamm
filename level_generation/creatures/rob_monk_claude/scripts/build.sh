#!/usr/bin/env bash
# rob_monk (Rise of Baa monks, T route) from the installed mm6_mnk1: tiers -> cord -> hem (graded) -> hood (graded).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_monk_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
rob=$repo/level_generation/creatures/rise_of_baa/scripts
base=$repo/assets_source/worlds/mm6/models/mm6_mnk1.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_monk.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_cord.glb" "$p/body_monk_cord.json"
python3 "$xt/add_region.py" "$p/work/build/2_cord.glb" "$p/work/build/3_hem.glb" "$p/body_monk_hem.json"
python3 "$rob/gradient_channel.py" "$p/work/build/3_hem.glb" "$p/work/build/3b_hem.glb" --channel 2 --axis 1 --full 0.55 --none 0.80
python3 "$xt/add_region.py" "$p/work/build/3b_hem.glb" "$p/work/build/4_hood.glb" "$p/body_monk_hood.json"
python3 "$rob/gradient_channel.py" "$p/work/build/4_hood.glb" "$p/export/rob_monk.glb" --channel 3 --axis 1 --full 1.58 --none 1.47
python3 "$xt/preview_tiers.py" "$p/export/rob_monk.glb" "$p/work/build/preview.png" rob_monk_a rob_monk_b rob_monk_c --mask
