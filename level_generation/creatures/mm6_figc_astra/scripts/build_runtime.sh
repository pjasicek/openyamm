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
mkdir -p "$p/review/s4"
export TMPDIR="$work" PATH="$scripts/bin:$PATH"
export LOD_REPAIR_RUN="$work/final" LOD_REPAIR_PYTHON="$far/venv/bin/python" LOD_RENDER_CULL=1
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1)
if [[ ${1:-} != publish && ${1:-} != repair ]]; then
    python3 "$scripts/candidate.py" --paint
    "$gl" -W ignore "$root/tools/prepare_actor_glb.py" "$work/paint.glb" "$work/lod0.glb"
    "${blender[@]}" --python "$scripts/near.py" --
    "$gl" -W ignore "$example/shrink_shadow_lods.py" "$work/lods.glb" "$work/shadow.glb" FighterChain
    "$gl" -W ignore "$shared/region_variants.py" "$work/shadow.glb" "$work/mapped.glb" "$p/textures/figc_ramps.json"
    "$gl" -W ignore "$example/fix_winding.py" "$work/mapped.glb" "$work/variants.glb"
fi
if [[ ${1:-} != publish ]]; then
    "$root/tools/heavy.sh" 16 "$LOD_REPAIR_PYTHON" "$far/scripts/repair.py" --source "$work/variants.glb" \
        --world mm6 --ladder 0.25/0.20 mm6_figc_astra
fi
if [[ ${1:-} == bake ]]; then exit; fi
"$root/tools/heavy.sh" 16 "$LOD_REPAIR_PYTHON" "$scripts/publish_review.py"
"$gl" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$p/export/mm6_figc_astra.glb" | tee "$p/review/s4/winding.txt"
