#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
C="$(dirname "$P")"
R="$(realpath "$P/../../..")"
glb="$P/export/mm7_m322_astra.glb"
review="$P/review/s2"
python3 -B "$S/gate2.py"
python3 -B "$S/xray.py"
python3 -B "$S/timing.py"
"$R/tools/heavy.sh" 6 python3 -B "$C/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m322.glb \
    --candidate "$glb" --set walking=Walking --set run=Jog | tee "$review/gait.txt"
"$R/tools/heavy.sh" 6 python3 -B "$C/rise_of_baa/scripts/grip_audit_gate.py" "$glb" --side L \
    --prop "$R/assets_source/worlds/mm7/models/mm7_m322_staff.glb" --node Sword --fps 60 \
    --json "$review/grip.json" | tee "$review/grip.txt"
"$R/tools/heavy.sh" 6 python3 -B "$C/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$glb" "$review/arm.json" \
    --side L=Left --side R=Right --exact --fps 60 --forearm ForeArm \
    --arm-names Shoulder,Arm,Elbow,ForeArm,Twist,Hand,Finger,Thumb,Index,Middle,Ring,Pinky | tee "$review/arm.txt"
