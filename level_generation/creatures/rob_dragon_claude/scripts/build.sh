#!/usr/bin/env bash
# rob_dragon (Rise of Baa dragons, T route, six skins) from the installed mm7_m182 (about 30 MB: run through
# rise_of_baa/scripts/heavyslot.sh): tiers -> preview. The base's four region channels are all used; no new regions.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_dragon_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m182.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/export/rob_dragon.glb" "$p/spec_dragon.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_dragon.glb" "$p/work/build/preview.png" \
  rob_dragon_a rob_dragon_b rob_dragon_c rob_dragon_d rob_dragon_e rob_dragon_f --views front,left
