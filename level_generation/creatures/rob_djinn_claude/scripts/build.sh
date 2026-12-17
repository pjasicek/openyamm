#!/usr/bin/env bash
# rob_djinn (Rise of Baa djinn, T route) from the installed mm6_djn: tiers (skin) -> tail -> vest (split from the skin by boxes, then redrawn smooth by vest_channel.py)
# -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_djinn_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm6/models/mm6_djn.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_djinn.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_tail.glb" "$p/body_djinn_tail.json"
python3 "$xt/add_region.py" "$p/work/build/2_tail.glb" "$p/work/build/3_vest.glb" "$p/body_djinn_vest.json"
python3 "$p/scripts/vest_channel.py" "$p/work/build/3_vest.glb" "$p/export/rob_djinn.glb" --bottom 1.25 --arm 0.34 --half-open 0.03 --v-slope 0.3
python3 "$xt/preview_tiers.py" "$p/export/rob_djinn.glb" "$p/work/build/preview.png" rob_djinn_a rob_djinn_b rob_djinn_c --mask
