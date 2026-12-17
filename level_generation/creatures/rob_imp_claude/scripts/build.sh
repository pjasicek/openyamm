#!/usr/bin/env bash
# rob_imp (Rise of Baa Imp, T route) from the installed mm6_wdm: tiers -> texture dedupe -> three body regions.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_imp_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm6/models/mm6_wdm.glb
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_imp.json"
python3 "$p/scripts/dedupe_textures.py" "$p/work/build/1_tiers.glb" "$p/work/build/2_dedup.glb"
python3 "$xt/add_region.py" "$p/work/build/2_dedup.glb" "$p/work/build/3_membrane.glb" "$p/body_imp_membrane.json" --mask-preview "$p/work/build/mask_membrane"
python3 "$xt/add_region.py" "$p/work/build/3_membrane.glb" "$p/work/build/4_bone.glb" "$p/body_imp_bone.json" --mask-preview "$p/work/build/mask_bone"
python3 "$xt/add_region.py" "$p/work/build/4_bone.glb" "$p/export/rob_imp.glb" "$p/body_imp_eyes.json" --mask-preview "$p/work/build/mask_eyes"
python3 "$xt/preview_tiers.py" "$p/export/rob_imp.glb" "$p/work/build/preview.png" rob_imp_a wdm_c --mask
