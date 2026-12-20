#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
c="$(realpath "$s/../..")"
p="$s/.."
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
h="$c/../../tools/heavy.sh"
candidate="$p/work/candidate.glb"
review="$p/review/s2"
if [[ ${1:-} == export ]]; then
    candidate="$p/export/mm6_mep.glb"
    review="$p/review/s4"
fi
if [[ ${1:-} != arm ]]; then
    "$h" 4 python3 -B "$c/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_mep.glb \
        --candidate "$candidate" | tee "$review/gait.txt"
fi
if [[ ${1:-} != gait ]]; then
    "$h" 4 python3 -B "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$candidate" "$review/arm.json" \
      --side L=Left --side R=Right --forearm Forearm --arm-names Clavicle,UpperArm,Elbow,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist --exact --fps 60
fi
