#!/usr/bin/env bash
# Replay the rig and clips after rebuilding the unrigged model. All outputs live in this project.
set -euo pipefail

project=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$project/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1

run_blender() {
    local script=$1
    shift
    "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$project/scripts/$script.py" -- "$@"
}

run_blender sources
"$heavy" 6 python3 -B "$project/scripts/audition.py"
"$heavy" 6 python3 -B "$project/scripts/motion.py"
"$heavy" 6 python3 -B "$project/scripts/candidate.py"
run_blender rig
"$heavy" 6 python3 -B "$project/scripts/motion.py" Look
run_blender contact 1 Standing Walking Jog Attack Cast Hit Fidget Death Dead Look evaluated
"$heavy" 6 python3 -B "$project/scripts/gate2.py"
"$heavy" 6 env PYTHONPATH="$project/../claude_shared/floor" python3 -B "$project/../mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$project/work/candidate.glb" "$project/review/s2/arm.json" --side L=Left --side R=Right --exact --fps 60 --forearm ForeArm --arm-names Shoulder,Arm,Elbow,ForeArm,Twist,Hand,Finger,Thumb,Index,Middle,Ring,Pinky | tee "$project/review/s2/arm.txt"
"$heavy" 6 python3 -B "$project/../claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_cle.glb --candidate "$project/work/candidate.glb" --set walking=Walking | tee "$project/review/s2/gait.txt"
"$heavy" 24 g++ -O3 -std=c++20 -shared -fPIC "$project/scripts/clay.cpp" -o "$project/work/clay.so"
"$heavy" 6 python3 -B "$project/scripts/strips.py"
