#!/usr/bin/env bash
# Soldier emblem candidate (rob_POLISH): the polished LOD0 images of work/<tag> put into the installed rob_soldier
# (the grip lane's v3, meshes and clips untouched), then the far LODs' maps re-transferred from LOD0
# (fix_variant_maps.py --all --param, as the lane's step 7) -> work/<tag>_candidate.glb, and a mesh check against
# the source. Usage: build_candidate.sh <tag> [source glb, default the installed rob_soldier]
set -euo pipefail
tag=$1
src=${2:-/home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_soldier.glb}
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier
L=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude
PARAM=$L/work/rob_soldier_20261211_000038/rob_soldier/r25_12.built.glb
W=$R/work/$tag
sha256sum "$src" | tee "$R/work/${tag}_source_sha256.txt"
python3 "$R/scripts/polish_glb_images.py" put "$src" "$R/work/${tag}_lod0.glb" \
  gua_basecolor="$W/gua_basecolor.png" gua_region_mask="$W/gua_region_mask.png" gua_normal_1k="$W/gua_normal_1k.png" \
  rob_b_basecolor="$W/rob_b_basecolor.png" rob_b_region_mask="$W/rob_b_region_mask.png" rob_b_normal="$W/rob_b_normal.png"
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 8 "$L/venv/bin/python" "$L/scripts/fix_variant_maps.py" \
  "$R/work/${tag}_lod0.glb" "$R/work/${tag}_candidate.glb" --all --param "$PARAM" 2>&1 | tail -12
python3 "$R/scripts/compare_lods.py" "$src" "$R/work/${tag}_candidate.glb"
sha256sum "$R/work/${tag}_candidate.glb"
