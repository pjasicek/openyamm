#!/bin/bash
# Mask debug of the emblem pass on the installed source (EMBLEM_DEBUG=1) into work/dbg_<tag>, then crops of the
# rendered albedo, the debug masks and the output base over a UV box for both tiers.
# Usage: debug_b.sh <tag> <x0> <y0> <x1> <y1> [tiers, default ab]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_soldier
PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
PEEK=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n/polish/scripts/peek.py
tag=$1
tiers=${6:-ab}
out=$R/work/dbg_$tag
EMBLEM_DEBUG=1 "$PY" "$R/scripts/polish_emblem.py" /home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_soldier.glb "$out" "$tiers" \
  | grep -v "^/home" | cut -c1-300
imgs=()
[[ $tiers == *a* ]] && imgs+=("$out/rendered_before_a.png" "$out/debug_a.png" "$out/rendered_after_a.png")
[[ $tiers == *b* ]] && imgs+=("$out/rendered_before_b.png" "$out/debug_b.png" "$out/rendered_after_b.png")
python3 "$PEEK" "$R/work/dbg_${tag}_crop.png" "$2" "$3" "$4" "$5" "${imgs[@]}" --size 420
echo "CROP $R/work/dbg_${tag}_crop.png"
