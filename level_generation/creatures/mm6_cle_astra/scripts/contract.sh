#!/usr/bin/env bash
# Replay the rig and clips after rebuilding the unrigged model. All outputs live in this project.
set -euo pipefail

project=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$project/../../../tools/heavy.sh"
stage=${1:-s4}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1

"$heavy" 6 env PYTHONPATH="$project/../claude_shared/floor" python3 -B "$project/../mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$project/export/mm6_cle.glb" "$project/review/$stage/arm.json" --side L=Left --side R=Right --exact --fps 60 --forearm ForeArm --arm-names Shoulder,Arm,Elbow,ForeArm,Twist,Hand,Finger,Thumb,Index,Middle,Ring,Pinky | tee "$project/review/$stage/arm.txt"
"$heavy" 6 python3 -B "$project/../claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_cle.glb --candidate "$project/export/mm6_cle.glb" --set walking=Walking | tee "$project/review/$stage/gait.txt"
"$heavy" 5 python3 -B "$project/../claude_shared/texture_quality.py" "$project/export/mm6_cle.glb" --json "$project/review/$stage/uv.json"
"$heavy" 4 python3 -B "$project/../../decorations/mm8_3d/animated/scripts/check_winding.py" "$project/export/mm6_cle.glb" | tee "$project/review/$stage/winding.txt"
"$heavy" 4 python3 -B "$project/../../decorations/mm8_3d/animated/scripts/check_winding.py" "$project/export/mm6_cle_staff_astra.glb" | tee "$project/review/$stage/staff_winding.txt"
