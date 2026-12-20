#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
r=$(realpath "$p/../../..")
g="$p/work/s6/shoulders.glb"
out="$p/review/s6"
i="$p/review/inputs"
export PYTHONPATH="$c/claude_shared/floor" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
run() { "$r/tools/heavy.sh" 6 python3 "$@"; }
case "$1" in
traces)
    for label in before after; do
        file="$g"
        if [[ $label == before ]]; then file="$p/work/s5b/attack.glb"; fi
        python3 "$i/arm_trace.py" "$file" Attack > "$out/arm_$label.txt"
        python3 "$i/attack_trace.py" "$file" > "$out/attack_$label.txt"
        python3 "$i/stretch_spots.py" "$file" Attack .85 > "$out/stretch_R_$label.txt"
        python3 "$i/stretch_spots.py" "$file" Attack .85 --left > "$out/stretch_L_$label.txt"
        for side in R L; do
            python3 "$i/cap_weights_side.py" "$file" Attack .85 "$side" > "$out/cap_${side}_$label.txt"
        done
        python3 "$i/helper_probe.py" "$file" > "$out/helpers_$label.txt"
    done
    cmp "$out/arm_before.txt" "$out/arm_after.txt"
    cmp "$out/attack_before.txt" "$out/attack_after.txt"
    python3 "$c/mm6_nobl_astra/review/inputs/lead_jumps.py" "$g" Attack Hit Death Fidget > "$out/joins.txt"
    cmp "$out/joins.txt" <(python3 "$c/mm6_nobl_astra/review/inputs/lead_jumps.py" "$p/work/s5b/attack.glb" Attack Hit Death Fidget)
    python3 "$i/motion_strength.py" Standing,Walking,Jog,Running,Sprint,Attack,Hit,Death,Dead,Fidget "$g" > "$out/strength.txt"
    python3 "$s/feet.py" "$g" > "$out/feet.txt"
    bash "$s/step.sh" wrist "$g" "$out/wrists.csv" > "$p/work/s6/wrist.log"
    grep '^GATE ' "$p/work/s6/wrist.log" > "$out/wrists.txt"
    if grep -q 'FAIL' "$out/wrists.txt"; then exit 1; fi
    run "$c/claude_shared/reduction_uv_audit.py" "$g" "$p/work/s5b/attack.glb" --json "$out/uv.json" > "$out/uv.txt"
    ;;
motion)
    run "$s/contact5b.py" s6
    run "$s/measure5b.py" s6
    run "$s/motion5.py" s6
    run "$s/floor5b.py" s6
    ;;
grip|arm|gait)
    "$r/tools/heavy.sh" 6 bash "$s/gates.sh" "$1" stage6 ;;
*) exit 2 ;;
esac
