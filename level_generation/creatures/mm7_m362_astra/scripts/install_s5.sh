#!/bin/bash
# Install the stage 5 (wax repair) candidate over mm7_m362.glb. Backup of the stage 4 source: work/before_s5/.
set -e
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/mm7_m362_astra
sha256sum assets_source/worlds/mm7/models/mm7_m362.glb "$P/work/before_s5/mm7_m362.glb" "$P/export/mm7_m362_s5.glb"
tools/heavy.sh 8 python3 tools/install_model.py "$P/export/mm7_m362_s5.glb" --world mm7 --name mm7_m362.glb
sha256sum assets_source/worlds/mm7/models/mm7_m362.glb
./build/game/openyamm --headless-validate-actor-models --all-worlds 2>&1 | tail -3
