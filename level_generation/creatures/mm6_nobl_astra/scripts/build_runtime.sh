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
mkdir -p "$p/review/s4" "$p/export"
export TMPDIR="$work" PATH="$scripts/bin:$PATH"
export LOD_REPAIR_RUN="$work/final" LOD_REPAIR_PYTHON="$far/venv/bin/python" LOD_RENDER_CULL=1
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
blender=("$root/tools/heavy.sh" 16 timeout 500 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1)
if [[ ${1:-} != publish && ${1:-} != repair ]]; then
    "$root/tools/heavy.sh" 4 python3 "$scripts/runtime_mask.py"
    "$root/tools/heavy.sh" 4 python3 "$scripts/candidate.py" paint runtime
    "$gl" -W ignore "$root/tools/prepare_actor_glb.py" "$work/paint.glb" "$work/lod0.glb"
    "${blender[@]}" --python "$scripts/near.py" --
    "$gl" -W ignore "$example/shrink_shadow_lods.py" "$work/lods.glb" "$work/shadow.glb" Swordsman
    "$gl" -W ignore "$example/fix_winding.py" "$work/shadow.glb" "$work/variants.glb"
fi
if [[ ${1:-} != publish ]]; then
    "$root/tools/heavy.sh" 16 timeout 1500 "$LOD_REPAIR_PYTHON" "$far/scripts/repair.py" --source "$work/variants.glb" \
        --world mm6 --ladder 0.184/0.100,c0.184/0.100,0.20/0.112 mm6_nobl_astra
    "$root/tools/heavy.sh" 16 timeout 900 "$LOD_REPAIR_PYTHON" "$scripts/far.py"
fi
if [[ ${1:-} == bake ]]; then exit; fi
"$root/tools/heavy.sh" 16 timeout 900 "$LOD_REPAIR_PYTHON" "$scripts/publish_review.py"
"$root/tools/heavy.sh" 16 "$LOD_REPAIR_PYTHON" "$scripts/sword_lods.py"
"$gl" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$p/export/mm6_nobl_astra.glb" "$p/export/mm6_nobl_sword_astra.glb" | tee "$p/review/s4/winding.txt"
