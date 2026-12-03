#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
cp "$p/review/motion/arms.json" "$p/work/arms-pass2.json"
cp "$p/review/motion/continuity.json" "$p/work/support-pass2.json"
tools/run_creature_blender.sh level_generation/creatures/mm6_hrp_rework_codex/scripts/charts.py 3 body3
python3 "$p/scripts/paint.py"
python3 "$p/scripts/fit.py" "$p/work/repainted.glb" --fold-far
python3 "$p/scripts/continuity.py"
python3 "$p/../claude_shared/motion_audit.py" "$p/export/mm6_hrp.glb" --out "$p/review/motion/after"
python3 "$p/scripts/arm_hand_gate.py" "$p/export/mm6_hrp.glb" "$p/review/motion/arms.json" --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact
bash "$p/scripts/confirm.sh"
python3 "$p/scripts/summary.py"
bash "$p/scripts/fall-final.sh"
