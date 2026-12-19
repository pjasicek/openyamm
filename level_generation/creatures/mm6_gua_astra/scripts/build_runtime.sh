#!/usr/bin/env bash
set -euo pipefail
scripts="$(dirname "$(realpath "$0")")"
p="$(dirname "$scripts")"
root="$(realpath "$p/../../..")"
work="$p/work"
shared="$p/../claude_shared"
example="$p/../mm6_pfem_rebuild_claude/scripts"
far="$p/../lod_repair_claude"
gl="$shared/gltf_venv/bin/python"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1)
"${blender[@]}" --python "$scripts/export.py" --
"$gl" -W ignore "$root/tools/prepare_actor_glb.py" "$work/paint.glb" "$work/lod0.glb"
"${blender[@]}" --python "$scripts/near.py" --
"$gl" -W ignore "$example/shrink_shadow_lods.py" "$work/lods.glb" "$work/shadow.glb" Guard
"$gl" -W ignore "$shared/region_variants.py" "$work/shadow.glb" "$work/mapped.glb" "$p/textures/gua_ramps.json"
"$gl" -W ignore "$example/fix_winding.py" "$work/mapped.glb" "$work/variants.glb"
export LOD_REPAIR_RUN="$work/far" LOD_REPAIR_PYTHON="$far/venv/bin/python" LOD_RENDER_CULL=1
"$root/tools/heavy.sh" 16 "$LOD_REPAIR_PYTHON" "$far/scripts/repair.py" --source "$work/variants.glb" \
    --world mm6 mm6_gua_astra
"$root/tools/heavy.sh" 16 "$LOD_REPAIR_PYTHON" "$scripts/publish_review.py"
"$gl" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$p/export/mm6_gua_astra.glb" | tee "$p/review/s4/winding.txt"
