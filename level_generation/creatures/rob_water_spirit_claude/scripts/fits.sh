#!/usr/bin/env bash
# Fits of the cut body (geom v3) to each tier's side (03_left) and front (01_front) master, for the part outlines.
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
for t in a b c; do
  d=$here/references_hd; [[ $t != a ]] && d=$d/tier_$t
  for v in side front; do
    [[ -e $here/work/fit/${t}_$v.json ]] && continue
    m=03_left; [[ $v == front ]] && m=01_front
    "$G" "$here/scripts/fit_views.py" "$here/work/geom_v3_preview.glb" "$d/$m.png" $v "$here/work/fit/${t}_$v.json" \
      "$here/review/fit_${t}_$v.png" | cut -c1-160
  done
done
