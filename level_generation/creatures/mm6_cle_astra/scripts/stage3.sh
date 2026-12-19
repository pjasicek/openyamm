#!/usr/bin/env bash
# Offline from the frozen UVs, baked AO and downloaded returns. No paid calls.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
tools="$(dirname "$p")/claude_shared"
heavy="$(dirname "$(dirname "$(dirname "$p")")")/tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
blender_stage3() {
    local script="$1"
    shift
    "$heavy" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/$script.py" -- "$@"
}
"$heavy" 4 python3 "$s/portrait_gate.py"
"$heavy" 4 python3 "$s/brightness.py"
"$heavy" 4 python3 "$s/returns.py"
"$heavy" 4 "$tools/sparrow_venv/py/bin/python" "$s/uv_overlap.py" body head staff
"$heavy" 12 python3 "$s/paint.py"
"$heavy" 12 bash "$s/finish.sh"
"$heavy" 6 python3 "$s/staff_paint.py"
blender_stage3 staff_material
"$heavy" 4 python3 "$tools/texture_quality.py" "$p/work/staff_paint.glb" --json "$p/review/s3/staff_after.json"
blender_stage3 materials
blender_stage3 static paint
"$heavy" 6 python3 "$s/uv_check.py" after
"$heavy" 7 python3 "$s/maps_check.py"
"$heavy" 4 python3 "$s/company.py"
blender_stage3 lit head_06 head_07 head_08 head_09 head_10 eye_{2,4}_{0,29,80,180,-81} \
    {a,b,c}_{front,turn,side,rear,back,inside,hem,slit} {Attack,Cast}_{front,side,back,under,pit} \
    pfem pman gua line hand_L hand_R belt bib boots staff staff_top staff_wood staff_foot
"$heavy" 4 python3 "$s/sheets.py"
