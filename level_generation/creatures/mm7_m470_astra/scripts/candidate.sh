#!/usr/bin/env bash
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
C=$(dirname "$P")
D=$P/review/stopB3
G=$P/export/mm7_m470.glb
for job in "$@"; do
    case "$job" in
        grade) python3 "$S/grade.py" | tee "$D/grade.txt" ;;
        paint) python3 "$S/compose.py" | tee "$D/grade.txt" ;;
        far|reduce) bash "$S/relief.sh" "$job" ;;
        pack) python3 "$S/export.py" --final
              python3 "$C/claude_shared/region_variants.py" "$P/work/uncoloured.glb" "$G" "$P/work/maps/ramps.json"
              python3 "$C/opus_wave/check_glb.py" "$G" | tee "$D/check.txt" ;;
        wax) python3 "$S/wax_probe.py" | tee "$D/wax.txt"
             python3 "$C/claude_shared/texture_quality.py" "$G" --heatmap "$D/uv" --json "$D/quality.json" | tee "$D/quality.txt" ;;
        allframes) for i in 0 1 2 3 4 5 6 7; do
                python3 "$S/reduce/holes.py" "$i" "$G"
            done | tee "$D/allframes.txt" ;;
        far_gait) printf '%s\n' 1 2 3 4 5 6 7 | xargs -P 3 -n 1 python3 "$S/far_check.py"
            for i in 1 2 3 4 5 6 7; do
                grep -q '^PASSED' "$D/gait_mesh$i.txt"
                test "$(grep -c '^exit 0' "$D/gait_mesh$i.txt")" -eq 2
            done ;;
        gates) bash "$S/run.sh" measure study collar scan check live trace gait look ;;
        game) bash "$S/game.sh" copy cook day dungeon old_dungeon lod2 lod3 fight look ;;
        grade_review) python3 "$S/game_sheets.py" --grade
            python3 "$S/bind.py" --ready
            python3 "$S/contract.py" | tee "$D/contract.txt" ;;
        ready) python3 "$S/bind.py" --ready ;;
        *) bash "$S/run.sh" "$job" ;;
    esac
done
