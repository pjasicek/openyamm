#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
if [[ ${1:-} != maps-ready ]]; then
    "$root/tools/heavy.sh" 8 python3 -B "$s/paint4b.py"
fi
"$root/tools/heavy.sh" 8 "$p/../lod_repair_claude/venv/bin/python" -B "$s/export4b.py"
for model in mm6_sor1_astra mm6_sor1_staff_astra; do
    "$root/tools/heavy.sh" 6 python3 -B "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
        "$p/export/$model.glb" | tee "$p/review/s4b/$model.winding.txt"
    grep -q 'inverted closed parts: 0' "$p/review/s4b/$model.winding.txt"
done
