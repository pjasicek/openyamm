#!/usr/bin/env bash
set -euo pipefail
scripts="$(dirname "$(realpath "$0")")"
p="$(dirname "$scripts")"
root="$(realpath "$p/../../..")"
work="$p/work"
shared="$p/../claude_shared"
example="$p/../mm6_pfem_rebuild_claude/scripts"
gl="$shared/gltf_venv/bin/python"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
blender=("$root/tools/heavy.sh" 16 "$root/tools/run_creature_blender.sh")
rel="$(realpath --relative-to="$root" "$scripts")"
far="$p/../lod_repair_claude"
out="$work/locked"
run_lod() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" "$@"
}
run_check() {
    "$root/tools/heavy.sh" 12 python3 "$scripts/$1.py"
}

mkdir -p "$p/review/s4" "$p/review/lods" "$out"
if (( $# == 0 )); then set -- recolour publish check review; fi
for step in "$@"; do
    case "$step" in
        build)
            "${blender[@]}" "$rel/export.py"
            "$gl" -W ignore "$root/tools/prepare_actor_glb.py" "$work/paint.glb" "$work/lod0.glb"
            "${blender[@]}" "$rel/near.py"
            "$gl" -W ignore "$example/shrink_shadow_lods.py" "$work/lods.glb" "$work/shadow.glb" Peasant
            "$gl" -W ignore "$scripts/variants.py" ;;
        reduce)
            run_lod "$scripts/reduce.py"
            run_lod "$far/scripts/unwrap_lods.py" "$work/reduced.glb" Peasant "$out/bake" 2:512,3:256
            run_lod "$far/scripts/transfer_textures.py" "$work/reduced.glb" Peasant "$out/bake" ;;
        recolour)
            run_check recolour
            run_lod "$far/scripts/transfer_textures.py" "$work/reduced.glb" Peasant "$out/bake" ;;
        publish)
            LOD_RENDER_CULL=1 run_lod "$scripts/publish_review.py"
            "$gl" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$p/export/mm6_pman_astra.glb" | tee "$p/review/s4/winding.txt" ;;
        check)
            run_check colour_gate
            run_check brightness
            run_check gate4
            "${blender[@]}" "$rel/reimport.py"
            run_check gait | tee "$p/review/gait_gate.txt" ;;
        review)
            run_check viewer
            run_check check_review
            run_check switches ;;
        *) echo "Unknown stage 4 step $step" >&2; exit 1 ;;
    esac
done
