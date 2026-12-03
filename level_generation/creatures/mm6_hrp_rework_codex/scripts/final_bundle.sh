#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
cp export/mm6_hrp.glb work/prefinal-death.glb
python3 scripts/skin_paths.py > work/logs/final-skin-paths.json
python3 scripts/fall_arc.py > work/logs/fall-arc.json
python3 scripts/arm_hand_gate.py export/mm6_hrp.glb review/motion/arms.json --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact > work/logs/final-arc-gate.log
bash scripts/confirm.sh
python3 scripts/summary.py
bash scripts/late_final.sh
