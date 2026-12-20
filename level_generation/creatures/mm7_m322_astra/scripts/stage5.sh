#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
R="$(realpath "$P/../../..")"
A="$P/review/s5"
mkdir -p "$A"
F="$(dirname "$P")/lod_repair_claude"
W="$P/work"
if (( $# == 0 )); then set -- head body near bake blend review viewer; fi
for step in "$@"; do
    case "$step" in
        head|body) "$R/tools/heavy.sh" 7 python3 -B "$S/complexion.py" "$step" ;;
        near)
            python3 -B "$S/repaint_glb.py" near
            "$R/tools/heavy.sh" 5 python3 -B "$S/seams.py" --s5 ;;
        bake)
            "$R/tools/heavy.sh" 8 "$F/venv/bin/python" -B "$F/scripts/transfer_textures.py" \
                "$W/transfer5.glb" Elf "$W/bake" | tee "$A/transfer.txt"
            "$R/tools/heavy.sh" 8 "$F/venv/bin/python" -B "$S/filter.py" --s5
            python3 -B "$S/repaint_glb.py" publish ;;
        blend)
            for script in materials studio; do
                "$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" \
                    "level_generation/creatures/mm7_m322_astra/scripts/$script.py"
            done ;;
        review)
            "$R/tools/heavy.sh" 5 python3 -B "$S/surface5.py"
            "$R/tools/heavy.sh" 6 python3 -B "$S/sheets5.py" ;;
        viewer)
            "$R/tools/heavy.sh" 8 python3 -B "$S/viewer.py" --s5
            "$R/tools/heavy.sh" 8 python3 -B "$S/browser.py" --s5 ;;
        *) echo "Unknown paint stage $step" >&2; exit 2 ;;
    esac
done
