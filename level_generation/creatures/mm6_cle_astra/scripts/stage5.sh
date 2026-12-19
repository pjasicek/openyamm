#!/usr/bin/env bash
# Offline rebuild of the arm animations from the accepted Stage 4b pair.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
heavy="$p/../../../tools/heavy.sh"
out="$p/review/s5"
export TMPDIR="$p/work/s5" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$TMPDIR/matplotlib"
mkdir -p "$out"
blender=("$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
if (( $# == 0 )); then set -- motion export wrist glb mesh contract viewer strips; fi
for step in "$@"; do
    case "$step" in
        motion) "$heavy" 6 python3 "$s/motion5.py" ;;
        export) "$heavy" 6 python3 "$s/export5.py" | tee "$out/export.txt" ;;
        wrist)
            "${blender[@]}" "$s/lead_wrist_gate.py" -- "$p/export/mm6_cle.glb" "$out/wrist.csv" | tee "$out/wrist.txt"
            test "$(grep -c ' ok 0/' "$out/wrist.txt")" -eq 18
            "$heavy" 6 python3 "$s/wrist5.py" ;;
        glb)
            "$heavy" 7 python3 "$s/gate4.py" s5
            "$heavy" 7 python3 "$s/lod_gate.py" s5 ;;
        mesh)
            "${blender[@]}" "$s/reimport.py" -- s5
            "${blender[@]}" "$s/contact.py" -- 1 s5 Standing Walking Jog Attack Cast Hit Fidget Death Dead Look evaluated
            "$heavy" 8 python3 "$s/hand_gate.py" s5 ;;
        contract) bash "$s/contract.sh" s5 ;;
        viewer)
            "$heavy" 8 python3 "$s/viewer.py" s5
            "$heavy" 8 python3 "$s/check_review.py" s5 ;;
        strips) "$heavy" 8 python3 "$s/strips5.py" ;;
        *) echo "Unknown stage 5 step $step" >&2; exit 1 ;;
    esac
done
