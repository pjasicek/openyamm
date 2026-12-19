#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
c="$(dirname "$p")"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if [ "$#" = 0 ]; then
    set -- source animate rig check arm gait pictures
fi
w="$p/work"
review="$p/review/s2"
if [ -n "${ASTRA3A:-}" ]; then
    w="$w/s3a"
    review="$p/review/s3a"
fi
for stage in "$@"; do
    case "$stage" in
        source) python3 -B "$s/audition.py"
            bash "$s/rebuild.sh" bind ;;
        animate)
            python3 -B "$s/motion.py"
            python3 -B "$s/neutral.py"
            python3 -B "$s/candidate.py"
            python3 -B "$s/look.py" ;;
        rig) bash "$s/rebuild.sh" rig ;;
        check)
            bash "$s/rebuild.sh" contact actual 1
            bash "$s/rebuild.sh" contact neutral 1 Rest
            bash "$s/rebuild.sh" contact skin 1 Look Forced
            python3 -B "$s/audit.py" ;;
        arm)
            PYTHONPATH="$c/claude_shared/floor" python3 -B "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" \
                "$w/candidate.glb" "$review/arm.json" --side L=Left --side R=Right --forearm ForeArm --arm-names Clavicle,UpperArm,ForeArm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist --exact --fps 60 ;;
        gait)
            python3 -B "$c/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_pmn2.glb \
                --candidate "$w/candidate.glb" | tee "$review/gait.txt" ;;
        pictures)
            bash "$s/rebuild.sh" lineup full
            python3 -B "$s/strips.py" ;;
        *) echo "Unknown stage $stage" >&2; exit 1 ;;
    esac
done
