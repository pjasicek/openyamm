#!/bin/bash
# Prototype run of polish_emblem.py on a GLB into work/<tag>, with UV crop sheets (whole emblem and an edge zoom).
# Usage: try_emblem.sh <tag> [glb, default the installed rob_soldier] [tiers]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier
PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
PEEK=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n/polish/scripts/peek.py
tag=$1
glb=${2:-/home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_soldier.glb}
tiers=${3:-ab}
out=$R/work/$tag
"$PY" "$R/scripts/polish_emblem.py" "$glb" "$out" "$tiers"
# tier A: the red smear on the gambeson above the sash (coordinator, e16 review), before the gutter fill
if [[ $tiers == *a* ]]; then
  "$PY" "$R/scripts/clean_smear.py" "$glb" "$out" "$out/smear_debug" | tail -1 | cut -c1-400
fi
# gutter re-fill last (TEXTURE_QUALITY_PASS.md): the old white or royal-blue gutter streaks round the emblem islands
# would bleed into the mip levels; the body's LOD0 primitive (Guard_A) carries the layout of every tier
maps=()
for f in gua_basecolor gua_region_mask gua_normal_1k rob_b_basecolor rob_b_region_mask rob_b_normal; do
  [[ -f $out/$f.png ]] && maps+=("$out/$f.png")
done
"$PY" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gutter_fill.py "$glb" "${maps[@]}" \
  --material Guard_A --in-place | tail -2
I=$R/work/installed_v2
python3 "$PEEK" "$R/work/${tag}_sheet.png" 0.6 0.0 0.82 0.17 "$I/gua_basecolor.png" "$out/gua_basecolor.png" \
    "$I/rob_b_basecolor.png" "$out/rob_b_basecolor.png" --size 640
python3 "$PEEK" "$R/work/${tag}_zoom.png" 0.64 0.02 0.72 0.09 "$I/gua_basecolor.png" "$out/gua_basecolor.png" \
    "$I/rob_b_basecolor.png" "$out/rob_b_basecolor.png" --size 640
