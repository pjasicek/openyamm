#!/usr/bin/env bash
# Offline material rebuild. The two-file installation is a separate, explicit step.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
w="$p/work/s4b"
root="$(realpath "$p/../../..")"
heavy="$root/tools/heavy.sh"
out="$p/review/s4b"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$w"
mkdir -p "$out" "$w"
if (( $# == 0 )); then set -- expression grade transfer verify; fi
for step in "$@"; do
    case "$step" in
        expression) "$heavy" 12 bash "$s/expression.sh" ;;
        grade) "$heavy" 8 python3 "$s/pigment4b.py" ;;
        transfer) "$heavy" 16 "$p/../lod_repair_claude/venv/bin/python" "$s/bake4b.py" ;;
        verify)
            "$heavy" 7 python3 "$s/maps_check.py" s4b
            ;&
        pack)
            "$heavy" 4 python3 "$s/export4b.py"
            "$heavy" 4 python3 "$s/staff_means.py"
            for name in mm6_cle mm6_cle_staff_astra; do
                "$heavy" 4 python3 "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                    "$p/export/$name.glb" | tee "$out/$name-winding.txt"
                grep -q 'inverted closed parts: 0$' "$out/$name-winding.txt"
            done ;;
        heads)
            "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
                --python "$s/lit.py" -- s4b head_{06,07,08,09,10} eye_{2,4,8}_{0,29,-81}
            "$heavy" 4 python3 "$s/sheets4.py" s4b head ;;
        *) echo "Unknown step $step" >&2; exit 1 ;;
    esac
done
