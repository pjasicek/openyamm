#!/usr/bin/env bash
# Tiers B and C runtime maps from their Meshy retextures (body with hair, work/body_bc_v2.glb, AO ao_body_bc_v2).
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude
for t in b c; do
  AO=textures/ao_body_bc_v2.png BODY=work/body_bc_v2.glb bash "$here/scripts/textures_tier.sh" $t meshy/body_retexture_${t}_v1
done
ls -la "$here"/textures/rob_b_* "$here"/textures/rob_c_*
