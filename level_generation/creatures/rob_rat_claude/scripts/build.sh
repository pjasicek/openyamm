#!/usr/bin/env bash
# rob_rat (Rise of Baa rats, T route; user 2026-12-10: darker, collar removed) from the installed mm6_rat:
# collar studs removed on a copy -> tiers -> skin channel (face, legs, belly) -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_rat_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm6/models/mm6_rat.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$p/scripts/remove_collar.py" "$base" "$p/work/build/0_nocollar.glb"
python3 "$xt/xeen_tiers.py" "$p/work/build/0_nocollar.glb" "$p/work/build/1_tiers.glb" "$p/spec_rat.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/export/rob_rat.glb" "$p/body_rat_skin.json" --mask-preview "$p/work/build/mask_skin"
python3 "$xt/preview_tiers.py" "$p/export/rob_rat.glb" "$p/work/build/preview.png" rob_rat_a rob_rat_b rob_rat_c --mask
