#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
w="$p/work"
r="$p/review/s2b"
g="$w/candidate.glb"
if [[ ${2:-} == stage4 || ${2:-} == stage5 ]]; then
    g="$p/export/mm7_m406_astra.glb"
    r="$p/review/s${2#stage}"
fi
root=$(realpath "$p/../../..")
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$w"
export PYTHONPATH="$c/claude_shared/floor"
if [[ ${2:-} == stage6 ]]; then
    g="$p/work/s6/shoulders.glb"
    r="$p/review/s6"
fi
check_in_blender() {
    "$root/tools/heavy.sh" 16 timeout 240 /snap/bin/blender --background --factory-startup --threads 4 \
        --python-exit-code 1 --python "$1" -- "$g" "${@:2}"
}
case "$1" in
    grip)
        python3 "$c/rise_of_baa/scripts/grip_audit_gate.py" "$g" --node Sword --prop "$w/before_install/mm7_m406_sword.glb" \
            --fps 60 --json "$r/grip.json" | tee "$r/grip.txt"
        ;;
    arm)
        python3 "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$g" "$r/arm.json" --side 'L= L ' --side 'R= R ' \
            --exact --fps 60 | tee "$r/arm.txt"
        ;;
    gait)
        python3 "$c/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m406.glb --candidate "$g" \
            --set stride_length=1.70 --set run_stride_length=2.08 --set sprint_stride_length=2.71 | tee "$r/gait.txt"
        ;;
    look)
        check_in_blender "$c/claude_shared/look_check.py" "$r/look.png" --neck 'Bip01 Neck' --head 'Bip01 Head' \
            --turns '0,0;60,0;-60,0;0,35;60,35;-60,35;0,-35;60,-35;-60,-35' --cols 3 --size 320 > "$w/look.log"
        ;;
    reduced)
        check_in_blender "$c/claude_shared/look_check.py" "$r/look_limited.png" --neck 'Bip01 Neck' --head 'Bip01 Head' \
            --turns '0,0;45,0;-45,0;0,25;45,25;-45,25;0,-18;45,-18;-45,-18' --cols 3 --size 320 > "$w/limited.log"
        ;;
    joints)
        python3 "$p/review/inputs/motion_strength.py" Standing,Walking,Jog,Running,Sprint,Attack,Hit,Death,Dead,Fidget "$g" > "$r/strength.txt"
        python3 "$c/mm6_nobl_astra/review/inputs/lead_jumps.py" "$g" Attack Hit Death Fidget > "$r/joins.txt"
        python3 "$s/feet.py" "$g" > "$r/feet.txt"
        check_in_blender "$s/wrist.py" "$r/wrists.csv" > "$w/wrist.log"
        grep '^GATE ' "$w/wrist.log" | tee "$r/wrists.txt"
        ;;
    *) exit 2 ;;
esac
