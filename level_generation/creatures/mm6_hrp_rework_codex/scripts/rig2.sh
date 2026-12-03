#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
cp work/shoulder_corrections.json work/shoulder-corrections-pass1.json
python3 scripts/fit.py work/repainted.glb --uncorrected
python3 scripts/clearance.py
python3 scripts/fit.py work/repainted.glb
python3 scripts/continuity.py
python3 ../claude_shared/motion_audit.py export/mm6_hrp.glb --out review/motion/after
python3 scripts/arm_hand_gate.py export/mm6_hrp.glb review/motion/arms.json --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact
bash scripts/postrig.sh
