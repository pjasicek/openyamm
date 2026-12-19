#!/usr/bin/env bash
set -euo pipefail
scripts="$(dirname "$(realpath "$0")")"
p="$(dirname "$scripts")"
root="$(realpath "$p/../../..")"
work="$p/work"
shared="$p/../claude_shared"
gl="$shared/gltf_venv/bin/python"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
rel="$scripts"
far="$p/../lod_repair_claude"
out="$work/locked"
run_lod() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" "$@"
}
run_check() {
    "$root/tools/heavy.sh" 12 python3 "$scripts/$1.py"
}

mkdir -p "$p/review/s4" "$p/review/lods" "$out"
if (( $# == 0 )); then set -- paint hands build reduce publish check review; fi
for step in "$@"; do
    case "$step" in
        paint)
            run_check paint
            "$root/tools/heavy.sh" 12 bash "$scripts/finish.sh"
            run_check maps_check ;;
        hands)
            run_check fist
            "${blender[@]}" "$rel/rounded.py" -- pose
            run_check hand_gate
            "${blender[@]}" "$rel/material4.py"
            "${blender[@]}" "$rel/lit.py" -- s4 hand_L head_{06,07,08,09,10} eye_{2,4,8}_{0,29,-81}
            "${blender[@]}" "$rel/details.py" -- s4 strips
            "$root/tools/heavy.sh" 4 python3 "$scripts/sheets4.py" hands head ;;
        build)
            run_lod "$scripts/prop4.py"
            "${blender[@]}" "$rel/material4.py"
            "${blender[@]}" "$rel/export.py"
            "$root/tools/heavy.sh" 6 "$gl" -W ignore "$root/tools/prepare_actor_glb.py" "$work/paint.glb" "$work/lod0.glb"
            ;&
        near)
            "${blender[@]}" "$rel/near.py"
            ;&
        shadows)
            run_lod "$scripts/shadows.py"
            "$root/tools/heavy.sh" 6 "$gl" -W ignore "$scripts/variants.py" ;;
        reduce)
            run_lod "$scripts/reduce.py"
            run_lod "$far/scripts/unwrap_lods.py" "$work/reduced.glb" Cleric "$out/bake" 2:512,3:256
            run_lod "$far/scripts/transfer_textures.py" "$work/reduced.glb" Cleric "$out/bake" ;;
        publish)
            LOD_RENDER_CULL=1 run_lod "$scripts/publish_review.py"
            "$root/tools/heavy.sh" 6 "$gl" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$p/export/mm6_cle.glb" | tee "$p/review/s4/winding.txt" ;;
        check)
            run_check daylight
            run_check contrast
            run_check gate4
            run_check lod_gate
            "${blender[@]}" "$rel/reimport.py"
            bash "$scripts/contract.sh" ;;
        review)
            run_check viewer
            run_check check_review ;;
        *) echo "Unknown stage 4 step $step" >&2; exit 1 ;;
    esac
done
