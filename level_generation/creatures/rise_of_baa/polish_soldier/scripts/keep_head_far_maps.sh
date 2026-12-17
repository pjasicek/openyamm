#!/usr/bin/env bash
# fix_variant_maps.py --all re-transfers the heads' far maps too (0 % by UV correspondence, nearest point): the
# emblem polish leaves the heads alone, so their LOD2/LOD3 maps go back to the installed source's bytes.
# Usage: keep_head_far_maps.sh <tag> [source glb, default the installed rob_soldier]  -> work/<tag>_final.glb
set -euo pipefail
tag=$1
src=${2:-/home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_soldier.glb}
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier
D=$R/work/${tag}_headfar
mkdir -p "$D"
names=()
for t in A B C; do for l in 2 3; do for k in basecolor mask mr normal; do names+=("GuardHead_${t}_LOD${l}_$k"); done; done; done
python3 "$R/scripts/polish_glb_images.py" dump "$src" "$D" "${names[@]}" | tail -1
args=()
for nm in "${names[@]}"; do args+=("$nm=$D/$nm.png"); done
python3 "$R/scripts/polish_glb_images.py" put "$R/work/${tag}_candidate.glb" "$R/work/${tag}_final.glb" "${args[@]}" | tail -1
python3 "$R/scripts/image_diff.py" "$src" "$R/work/${tag}_final.glb"
python3 "$R/scripts/compare_lods.py" "$src" "$R/work/${tag}_final.glb" | grep -c same
sha256sum "$R/work/${tag}_final.glb"
