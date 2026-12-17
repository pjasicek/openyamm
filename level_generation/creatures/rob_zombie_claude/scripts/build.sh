#!/usr/bin/env bash
# rob_zombie (Rise of Baa zombies, T route) from the installed mm7_m438: tiers -> skin channel -> headband -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_zombie_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m438.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_zombie.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_skin.glb" "$p/body_zombie_skin.json" --mask-preview "$p/work/build/mask_skin"
python3 "$xt/add_region.py" "$p/work/build/2_skin.glb" "$p/work/build/9_colours.glb" "$p/body_zombie_headband.json" --mask-preview "$p/work/build/mask_band"
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/reverse_clip.py" "$p/work/build/9_colours.glb" "$p/export/rob_zombie.glb" --src Death --name Rise --slow 1.1:2.15:1.8 --hold-end 0.2
python3 "$xt/preview_tiers.py" "$p/export/rob_zombie.glb" "$p/work/build/preview.png" rob_zombie_a rob_zombie_b --mask
