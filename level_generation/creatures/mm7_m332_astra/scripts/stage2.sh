#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work"
export PYTHONPATH="$c/claude_shared/floor"
py() {
    "$root/tools/heavy.sh" 6 python3 -B "$@"
}
test_glb="$p/work/candidate.glb"
if [[ $# == 0 ]]; then
    set -- sample animate rig contact gait arm look aim audit pictures
fi
for stage in "$@"; do
    case "$stage" in
        sample) py "$s/takes.py" ;;
        animate) py "$s/motion.py"
                 py "$s/candidate.py" ;;
        rig) bash "$s/rebuild.sh" rig ;;
        contact) bash "$s/rebuild.sh" contact actual 1 ;;
        gait) py "$c/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m332.glb \
                --candidate "$test_glb" --set stride_length=1.224 --set run_stride_length=2.184 | tee "$p/review/gait.txt" ;;
        arm) py "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$test_glb" "$p/review/arm.json" \
                --side 'L= L ' --side 'R= R ' --arm-names Clavicle,UpperArm,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist,Bicep,Cap,Rim,Axilla,Elbow --exact --fps 60 ;;
        look) "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender --background --factory-startup --threads 4 \
                --python-exit-code 1 --python "$s/look.py" -- "$test_glb" "$p/review/look.png" \
                --turns '0,0;45,0;-45,0;0,-25;45,-25;-45,-25;0,25;45,25;-45,25;60,-35;-60,-35;60,35;-60,35;0,35;60,0;-60,0' --size 320 ;;
        aim) py "$s/aim.py"
             bash "$s/rebuild.sh" contact skin 1 Look ;;
        audit) py "$s/audit.py" | tee "$p/review/audit.txt"
               py "$s/results.py"
               py "$s/arm_review.py" ;;
        pictures) py "$s/strips.py"
                  py "$s/changes.py"
                  py "$s/arm_sheets.py" ;;
        *) echo "Unknown stage $stage" >&2; exit 1 ;;
    esac
done
