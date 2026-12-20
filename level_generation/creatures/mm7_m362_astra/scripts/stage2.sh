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
    set -- sample animate rig contact clearance gait arm look aim audit audition pictures
fi
for stage in "$@"; do
    case "$stage" in
        sample) py "$s/takes.py" ;;
        animate) py "$s/motion.py"
                 py "$s/candidate.py" ;;
        rig) bash "$s/rebuild.sh" rig ;;
        contact) bash "$s/rebuild.sh" contact actual 1 ;;
        clearance) py "$s/clearance.py" Fidget Standing Walking Jog Hit Death Dead | tee "$p/review/clearance.txt" ;;
        gait) py "$c/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m362.glb \
                --candidate "$test_glb" --set stride_length=1.33 --set run_stride_length=1.9433333 | tee "$p/review/gait.txt" ;;
        arm) py "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$test_glb" "$p/review/arm.json" \
                --side 'L= L ' --side 'R= R ' --forearm Twist --exact --fps 60 \
                --arm-names 'Clavicle,UpperArm,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist,Puff'
             py "$s/clearance.py" --arm | tee "$p/review/arm_gaps.txt" ;;
        look) "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender --background --factory-startup --threads 4 \
                --python-exit-code 1 --python "$c/claude_shared/look_check.py" -- "$test_glb" "$p/review/look.png" \
                --neck 'Bip01 Neck' --head 'Bip01 Head' --turns '0,0;45,0;-45,0;30,0;-30,0;45,-20;-45,-20;45,20;-45,20;0,20;0,-20;15,-10' --size 384 ;;
        aim) py "$s/aim.py" 30
             bash "$s/rebuild.sh" contact skin 1 Look ;;
        audit) py "$s/audit.py" | tee "$p/review/audit.txt" ;;
        audition) py "$s/strips.py" audition ;;
        pictures) py "$s/strips.py" ;;
        *) echo "Unknown stage $stage" >&2; exit 1 ;;
    esac
done
