#!/usr/bin/env bash
# rob_ghoul (Rise of Baa ghouls, T route) from the installed mm7_m470: tiers -> skin -> suit -> suit split -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_ghoul_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m470.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_ghoul.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_skin.glb" "$p/body_ghoul_skin.json"
python3 "$xt/add_region.py" "$p/work/build/2_skin.glb" "$p/work/build/3_suit.glb" "$p/body_ghoul_suit.json"
python3 "$xt/add_region.py" "$p/work/build/3_suit.glb" "$p/work/build/9_colours.glb" "$p/body_ghoul_split.json"
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/reverse_clip.py" "$p/work/build/9_colours.glb" "$p/export/rob_ghoul.glb" --src Death --name Rise --slow 1.1:2.15:1.8 --hold-end 0.2
python3 "$xt/preview_tiers.py" "$p/export/rob_ghoul.glb" "$p/work/build/preview.png" rob_ghoul_a rob_ghoul_b rob_ghoul_c --mask
