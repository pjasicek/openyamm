#!/usr/bin/env bash
# rob_earth_elemental (Rise of Baa earth elementals, T route) from the installed mm8_m504: tiers -> crevice mask ->
# emission (scripts/magma_mask.py: the crack network) on the Magma tier's material only -> preview. One material per tier draws every LOD (one atlas).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_earth_elemental_claude
xt=$repo/level_generation/creatures/xeen_tiers_claude
base=$repo/assets_source/worlds/mm8/models/mm8_m504.glb
GAMMA=${GAMMA:-1.0}
mkdir -p "$p/work/build" "$p/export"
python3 "$xt/xeen_tiers.py" "$base" "$p/work/build/1_tiers.glb" "$p/spec_earth_elemental.json"
python3 "$p/scripts/magma_mask.py" "$p/work/build/1_tiers.glb" "$p/work/build/magma_mask.png"
python3 "$repo/level_generation/creatures/claude_shared/emission.py" "$p/work/build/1_tiers.glb" \
  "$p/export/rob_earth_elemental.glb" --material EarthElemental_A_rob_earth_elemental_c \
  --mask "$p/work/build/magma_mask.png" --color rob_earth_elemental_c=1.0,0.2,0.03 --gamma "$GAMMA" --pulse 0.2,3
python3 "$xt/preview_tiers.py" "$p/export/rob_earth_elemental.glb" "$p/work/build/preview.png" \
  rob_earth_elemental_a rob_earth_elemental_b rob_earth_elemental_c
