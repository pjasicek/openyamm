#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
python3 "$p/scripts/detail_lock.py"
python3 "$p/scripts/geometry.py"
tools/run_creature_blender.sh "level_generation/creatures/mm6_hrp_rework_codex/scripts/charts.py" 0 2 3 refine
python3 "$p/scripts/paint.py"
python3 "$p/scripts/fit.py" "$p/work/repainted.glb"
python3 "$p/scripts/lod_checks.py"
python3 "$p/../claude_shared/motion_audit.py" "$p/export/mm6_hrp.glb" --out "$p/review/motion/after"
python3 "$p/scripts/arm_hand_gate.py" "$p/export/mm6_hrp.glb" "$p/review/motion/arms.json" --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact
