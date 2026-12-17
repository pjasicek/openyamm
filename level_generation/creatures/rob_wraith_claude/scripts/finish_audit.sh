#!/usr/bin/env bash
# Start with the accepted grip (work/corpse_fix/rob_wraith_pre_corpse.glb).
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
export OPENBLAS_NUM_THREADS=1
w=work/joint_fix
mkdir -p "$w"
bash scripts/corpse_fix.sh work/corpse_fix/rob_wraith_pre_corpse.glb "$w/rest.glb"
python3 scripts/crown_c.py "$w/rest.glb" "$w/crowned.glb" "$w/crowned.json"
python3 scripts/sleeve.py "$w/crowned.glb" "$w/cloth.glb"
python3 ../rise_of_baa/scripts/corpse_fix.py apply "$w/cloth.glb" export/rob_wraith.glb scripts/crown_rest_keys.json
