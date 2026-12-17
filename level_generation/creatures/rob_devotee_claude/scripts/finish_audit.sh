#!/bin/bash
# Apply over the F5 repaint. Pass "solve" to regenerate both hand poses from scratch.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$(dirname "$(realpath "$0")")/.."
g=../claude_shared/gltf_venv/bin/python
s=../rise_of_baa/scripts
w=work/corpse_fix
p=base/mm6_sor1_staff.glb
if [[ ${1:-} == solve ]]; then
    python3 scripts/turn_collar.py "$w/before.glb" "$w/collar.glb"
    "$g" "$s/fist_solve_rob.py" "$w/collar.glb" "$p" "$w/f3.glb" --side R --socket B_Staff \
        --radius .0105 --grip=-0.10,0.10 --keep-motion --fingers 4 --wrap --pack --wrap-target 122 --gap 0.13
    "$g" "$s/fist_solve_rob.py" "$w/f3.glb" "$p" "$w/virtual.glb" --side L --socket B_Staff --virtual \
        --place --centre --radius .013 --grip=-0.045,0.045 --wrap --pack --thumb-min-flex 15
    "$g" "$s/support_hand_rob.py" "$w/f3.glb" "$w/left1.glb" --props "$p" --socket B_Staff --side L \
        --fist "$w/virtual.glb.fist.json" --clips Attack --shaft-r .013 --on .105 --ramp .14 --min-hold .17
fi
o="$w/finish.glb"
python3 scripts/ease_support.py "$w/left1.glb" "$w/eased.glb"
python3 "$s/corpse_fix.py" apply "$w/eased.glb" "$o" scripts/de15.keys.json
python3 "$s/corpse_check.py" --family devotee --override "engine/models/rob_devotee.glb=$PWD/$o"
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$o"
"$g" "$s/grip_audit_gate.py" "$o" --side R --prop "$p" --node B_Staff
"$g" "$s/grip_audit_gate.py" "$o" --side L --prop "$p" --node B_Staff --json "$w/finish.left.json" || grep -q Attack "$w/finish.left.json"
python3 ../rise_of_baa/grip_audit/fixes/soldier_work/offhand_verdict.py "$w/finish.left.json" \
    --support "$w/left1.glb.support.json" --clips Attack
cp "$o" export/rob_devotee.glb
sha256sum export/rob_devotee.glb
