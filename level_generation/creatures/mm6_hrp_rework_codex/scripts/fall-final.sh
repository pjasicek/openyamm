#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
if python3 -c "import json;r=json.load(open('review/motion/arms.json'))['clips']['Death'];assert max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for v in r.values())<.65" 2>/dev/null; then exit 0; fi
cp export/mm6_hrp.glb work/prefinal-death.glb
python3 scripts/fall_arc.py > work/logs/fall-arc.json
python3 scripts/arm_hand_gate.py export/mm6_hrp.glb review/motion/arms.json --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact > work/logs/final-arc-gate.log
bash scripts/confirm.sh
python3 scripts/summary.py
