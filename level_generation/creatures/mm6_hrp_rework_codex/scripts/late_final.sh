#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
cp export/mm6_hrp.glb work/before-last-left.glb
python3 scripts/fall_arc.py --late-left > work/logs/late-left.json
python3 scripts/arm_hand_gate.py export/mm6_hrp.glb work/late-left-arms.json --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact > work/logs/late-left-arms.log
if python3 -c "import json;r=json.load(open('work/late-left-arms.json'))['clips']['Death'];assert max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for v in r.values())<2.1"; then
    cp work/late-left-arms.json review/motion/arms.json
    bash scripts/confirm.sh
    python3 scripts/summary.py
else
    cp work/before-last-left.glb export/mm6_hrp.glb
fi
