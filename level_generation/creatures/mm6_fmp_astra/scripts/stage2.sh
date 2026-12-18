#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if [ "$#" = 0 ]; then
    set -- source animate rig check arm gait pictures
fi
for stage in "$@"; do
    case "$stage" in
        source) python3 -B "$s/poses_source.py" ;;
        animate)
            python3 -B "$s/motion.py"
            python3 -B "$s/candidate.py"
            python3 -B "$s/look.py" ;;
        rig) bash "$s/rebuild.sh" rig ;;
        check)
            bash "$s/rebuild.sh" contact actual full
            python3 -B "$s/audit.py" ;;
        arm)
            PYTHONPATH="$c/claude_shared/floor" python3 -B "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" \
                "$p/work/candidate.glb" "$p/review/s2/arm.json" --side L=_L_ --side R=_R_ --exact --fps 60 ;;
        gait)
            python3 -B "$c/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_fmp.glb \
                --candidate "$p/work/candidate.glb" --set stride_length=1.07 --set run_stride_length=1.46 | tee "$p/review/s2/gait.txt" ;;
        pictures)
            "$root/tools/heavy.sh" 24 g++ -O3 -std=c++20 -shared -fPIC "$s/clay.cpp" -o "$p/work/clay.so"
            bash "$s/rebuild.sh" lineup full
            python3 -B "$s/strips.py" ;;
        *) echo "Unknown stage $stage" >&2; exit 1 ;;
    esac
done
