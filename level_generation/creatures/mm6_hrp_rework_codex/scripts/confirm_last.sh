#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
cp export/mm6_hrp.glb work/pre-exact-arm.glb
python3 scripts/final_clearance.py > work/logs/exact-arm.json
python3 scripts/arm_hand_gate.py export/mm6_hrp.glb work/exact-arm.json --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact > work/logs/exact-arm-gate.log
if python3 -c "import json;r=json.load(open('work/exact-arm.json'))['clips']['Death'];assert max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for v in r.values())<2.1"; then
    cp work/exact-arm.json review/motion/arms.json
    bash scripts/confirm.sh
    python3 scripts/summary.py
else
    cp work/pre-exact-arm.glb export/mm6_hrp.glb
fi
python3 scripts/report.py
bash scripts/select_final.sh
