#!/bin/bash
# Keep the cape split, collar fill and final LOD layout. Run after work/step4_build.sh.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
export OPENBLAS_NUM_THREADS=1
src=${1:-work/resume/pre/rob_outlaw.glb}
python3 scripts/close_fingers.py "$src" work/resume/hold.glb
python3 scripts/hood_patch.py work/resume/hold.glb work/resume/H5.glb
python3 ../rise_of_baa/scripts/wrist_patch.py work/resume/H5.glb work/resume/final.glb outlaw
for side in L R; do
    if [[ $side == L ]]; then
        prop=rob_outlaw_dagger_left
        node=Ybasedagger
    else
        prop=rob_outlaw_dagger
        node=Ybasesword
    fi
    ../claude_shared/gltf_venv/bin/python ../rise_of_baa/scripts/grip_audit_gate.py work/resume/final.glb \
        --side "$side" --prop "export/$prop.glb" --node "$node" --json "work/resume/final.$side.json"
done
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py work/resume/final.glb
cp work/resume/final.glb export/rob_outlaw.glb
sha256sum export/rob_outlaw.glb
