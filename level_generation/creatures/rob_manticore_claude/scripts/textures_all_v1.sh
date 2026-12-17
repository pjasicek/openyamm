#!/usr/bin/env bash
# All Manticore runtime maps from the v1 Meshy jobs: body tiers a, b, c (body UV v1) and the wings (wing UV v2).
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
for t in a b c; do
  echo "== body $t"
  bash "$here/scripts/textures_ma.sh" "$here/textures/ao_body_v1.png" "$here/meshy/body_${t}_v1" \
    "$here/textures/rob_ma_body_$t" "$here/work/uv_body_v1.npz"
done
echo "== wings"
bash "$here/scripts/textures_ma.sh" "$here/textures/ao_wings_v2.png" "$here/meshy/wings_retexture_v1" \
  "$here/textures/rob_ma_wings" "$here/work/uv_wings_v2.npz"
