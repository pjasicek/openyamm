#!/usr/bin/env bash
# Offline replay from the frozen UV layout and the two receipted returns.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
heavy="$root/tools/heavy.sh"
run_stage3_blender() {
    local script="$1"
    shift
    "$heavy" 16 "$root/tools/run_creature_blender.sh" "$(realpath --relative-to="$root" "$s/$script.py")" "$@"
}
if (( $# == 0 )); then set -- check ao paint pack pictures; fi
for step in "$@"; do
    case "$step" in
        check)
            "$heavy" 6 python3 "$s/returns.py"
            "$heavy" 6 python3 "$s/uv_check.py" before
            "$c/claude_shared/sparrow_venv/py/bin/python" "$s/uv_overlap.py"
            python3 "$s/game_tunic.py" ;;
        ao) run_stage3_blender ao ;;
        paint)
            "$heavy" 16 python3 "$s/paint.py"
            "$heavy" 12 bash "$s/finish.sh" ;;
        pack)
            "$heavy" 6 python3 "$s/maps_check.py"
            run_stage3_blender materials
            run_stage3_blender static paint
            "$heavy" 6 python3 "$s/uv_check.py" after ;;
        pictures)
            "$heavy" 6 python3 "$s/company.py"
            run_stage3_blender lit head_{06,07,08,10,09} eye_{2,4}_{0,27,-90,90,180} \
                {a,b,c}_{front,turn,side,back,hem,inside} neck hand_L hand_R belt band chest shoes \
                pfem gua Walking Jog bind01 bind02 mip{3,6,12} checker
            "$heavy" 6 python3 "$s/sheets.py" ;;
        *) echo "Unknown stage 3 step $step" >&2; exit 1 ;;
    esac
done
