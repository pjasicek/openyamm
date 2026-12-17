#!/bin/bash
# Continue from the solved t75b grip on r7.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
export OPENBLAS_NUM_THREADS=1
w=work/f1
p="$w/scimitar_thin0.75.glb"
python3 scripts/seat_finger.py "$w/fist_t75b.glb" "$w/finish.glb"
"$(realpath ../claude_shared/gltf_venv/bin/python)" ../rise_of_baa/scripts/grip_audit_gate.py \
    "$w/finish.glb" --node Sword --prop "$p" --side R --json "$w/finish.json"
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$w/finish.glb" "$p"
cp "$p" export/rob_wolf_raider_scimitar.glb
cp "$w/finish.glb" export/rob_wolf_raider.glb
sha256sum export/rob_wolf_raider{,_scimitar}.glb
