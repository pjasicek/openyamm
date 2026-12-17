#!/usr/bin/env bash
# rob_harpy (Rise of Baa harpies, T route) from the installed mm7_m262: skins -> whole wing (ch 0 grown) -> garments
# (ch 1 grown) -> thighs and legs (ch 2) -> skin (ch 3) -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_harpy_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m262.glb
b=$p/work/build
mkdir -p "$b" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$b/1_tiers.glb" "$p/spec_harpy.json"
python3 "$p/scripts/add_region_ext.py" "$b/1_tiers.glb" "$b/2_wings.glb" "$p/body_harpy_coverts.json" --mask-preview "$b/mask_wings"
python3 "$p/scripts/add_region_ext.py" "$b/2_wings.glb" "$b/3_garments.glb" "$p/body_harpy_garments.json" --mask-preview "$b/mask_garments"
python3 "$xt/add_region.py" "$b/3_garments.glb" "$b/4_legs.glb" "$p/body_harpy_legs.json" --mask-preview "$b/mask_legs"
python3 "$xt/add_region.py" "$b/4_legs.glb" "$p/export/rob_harpy.glb" "$p/body_harpy_skin.json" --mask-preview "$b/mask_skin"
python3 "$xt/preview_tiers.py" "$p/export/rob_harpy.glb" "$b/preview.png" rob_harpy_a rob_harpy_b rob_harpy_c --mask
