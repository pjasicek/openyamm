#!/usr/bin/env bash
# rob_skeleton (Rise of Baa skeletons, T route) from the installed mm7_m398:
# tiers (trousers) -> bones -> torso armour -> helmet, gauntlets and boots -> preview.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_skeleton_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m398.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_skeleton.json"
python3 "$xt/add_region.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_bone.glb" "$p/body_skeleton_bone.json"
python3 "$xt/add_region.py" "$p/work/build/2_bone.glb" "$p/work/build/3_torso.glb" "$p/body_skeleton_torso.json"
python3 "$xt/add_region.py" "$p/work/build/3_torso.glb" "$p/export/rob_skeleton.glb" "$p/body_skeleton_limbs.json"
python3 "$xt/preview_tiers.py" "$p/export/rob_skeleton.glb" "$p/work/build/preview.png" rob_skeleton_a rob_skeleton_b rob_skeleton_c --mask
