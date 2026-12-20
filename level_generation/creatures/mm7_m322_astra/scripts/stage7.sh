#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
C="$(dirname "$P")"
R="$(realpath "$P/../../..")"
A="$P/review/s7"
G="$P/export/mm7_m322_astra.glb"
F="$C/lod_repair_claude/venv/bin/python"
mkdir -p "$A"
if (( $# == 0 )); then set -- near bake check blend review viewer; fi
for step in "$@"; do
    case "$step" in
        near)
            "$R/tools/heavy.sh" 6 python3 -B "$S/light7.py"
            python3 -B "$S/jaw.py" ;;
        bake)
            "$R/tools/heavy.sh" 8 "$F" -B "$S/bake7.py" ;;
        check)
            "$R/tools/heavy.sh" 6 "$C/claude_shared/gltf_venv/bin/python" -W ignore \
                "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$G" | tee "$A/winding.txt"
            "$R/tools/heavy.sh" 6 "$F" -B "$C/audit_mm678_20261111/lod_audit/shadow_check.py" 99.97 "$G" | tee "$A/shadow.json"
            "$R/tools/heavy.sh" 6 python3 -B "$S/check7.py" ;;
        blend)
            "$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" \
                "level_generation/creatures/mm7_m322_astra/scripts/blend7.py" ;;
        review)
            "$R/tools/heavy.sh" 6 python3 -B "$S/sheets7.py" ;;
        viewer)
            "$R/tools/heavy.sh" 8 python3 -B "$S/viewer.py" --s7 ;;
        *) echo "Unknown stage 7 step $step" >&2; exit 2 ;;
    esac
done
