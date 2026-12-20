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
    set -- sample audition animate rig contact gait wrist arm look look_walk aim probes audit s2c pictures video
fi
for stage in "$@"; do
    case "$stage" in
        repose) py "$s/repose.py"
                py "$s/candidate.py" ;;
        sample) py "$s/takes.py" ;;
        animate) py "$s/motion.py"
                 py "$s/candidate.py" ;;
        rig) bash "$s/rebuild.sh" rig ;;
        contact) bash "$s/rebuild.sh" contact actual 1
                 bash "$s/rebuild.sh" fitting ;;
        gait) py "$c/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m342.glb \
                --candidate "$test_glb" --set stride_length=1.28 --set run_stride_length=1.799  | tee "$p/review/gait.txt" ;;
        arm) py "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$test_glb" "$p/review/arm.json" \
                --side 'L= L ' --side 'R= R ' --exact --fps 60 ;;
        look|look_walk)
              clip="Standing"
              sheet="$p/review/look.png"
              if [[ "$stage" == look_walk ]]; then
                  clip="Walk2"
                  sheet="$p/review/s2c/look_walk.png"
              fi
              "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender --background --factory-startup --threads 4 \
                --python-exit-code 1 --python "$c/claude_shared/look_check.py" -- "$test_glb" "$sheet" --clip "$clip" \
                --neck 'FHP Neck' --head 'FHP Head' --turns '0,0;45,0;-45,0;30,0;45,-20;-45,-20;45,20;-45,20;0,20;0,-20;30,-15;-30,15' --size 384 ;;
        aim) py "$s/aim.py"
             bash "$s/rebuild.sh" contact skin 1 Look ;;
        s2c) py "$s/metrics2b.py"
             py "$s/backfaces.py" ;;
        pack) py "$s/motion.py" pack
              py "$s/candidate.py" ;;
        wrist) bash "$s/rebuild.sh" wrist "$test_glb" "$p/review/wrist.csv" | tee "$p/review/wrist.txt" ;;
        probes) py "$s/feet.py" "$test_glb" > "$p/review/feet.txt"
                py "$s/jumps.py" "$test_glb" Standing Walk2 Walking Jog Hit Death Dead Fidget > "$p/review/jumps.txt" ;;
        audit) py "$s/audit.py" | tee "$p/review/audit.txt" ;;
        audition) py "$s/strips.py" audition ;;
        video) py "$s/strips.py" video ;;
        pictures) py "$s/strips.py" ;;
        *) echo "Unknown stage $stage" >&2; exit 1 ;;
    esac
done
