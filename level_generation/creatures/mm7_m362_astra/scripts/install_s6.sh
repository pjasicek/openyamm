#!/bin/bash
# Install the stage 6 (LOD0 reduction) candidate over mm7_m362.glb. Backup of the stage 5 source: work/before_s6/.
set -e
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/mm7_m362_astra
sha256sum assets_source/worlds/mm7/models/mm7_m362.glb "$P/work/before_s6/mm7_m362.glb" "$P/export/mm7_m362_s6.glb"
tools/heavy.sh 8 python3 tools/install_model.py "$P/export/mm7_m362_s6.glb" --world mm7 --name mm7_m362.glb
sha256sum assets_source/worlds/mm7/models/mm7_m362.glb
./build/game/openyamm --headless-validate-actor-models --all-worlds 2>&1 | tail -3
