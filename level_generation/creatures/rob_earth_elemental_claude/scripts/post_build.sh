#!/usr/bin/env bash
# rob_earth_elemental T2R (lane B3): b3_build.sh's family step: the death rubble's UVs on the new layout
# (rubble_uv.py), then C's magma emission from C's own paint (magma_c.sh, once its mask exists).
# Usage: post_build.sh <in glb> <out glb>
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_earth_elemental_claude
python3 "$P/scripts/rubble_uv.py" "$1" "$P/work/tiers_rubble.glb" | tail -4
if [[ -f $P/scripts/magma_c.sh ]]; then
    bash "$P/scripts/magma_c.sh" "$P/work/tiers_rubble.glb" "$2"
else
    cp "$P/work/tiers_rubble.glb" "$2"
fi
