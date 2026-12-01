#!/usr/bin/env bash
# Pose-aware step -> runtime candidate, the creature project's runtime order with only LOD0 replaced:
#   swap_mp.py (index buffers into the installed LOD0; every vertex attribute, material, variant, image, clip, node and socket exact)
#   -> build_lods.py (tools/build_actor_lods.py LOD1, protected extremes / corpse contact, snapped) -> carry_variants.py
#   -> lodrepair strip_lod_materials.py (the installed _LOD2/_LOD3 copies, now unused) -> lodrepair/scripts/repair.py (LOD playbook far
#   ladder, project copy as the creature project ran it) -> verify_far_only.py -> check_winding.py -> uv_escape.py.
# Use a new tag per run (repair.py keeps lodrepair/work/<tag>/). Usage: build_cand.sh <mp npz under work/, e.g. mp_b_r90> [out glb]
set -euo pipefail
tag=$1; cd "$(dirname "$0")/.."; here=$PWD; R="$(cd ../../.. && pwd)"
stem=$(python3 -c "import sys; sys.path.insert(0,'scripts'); import cfg; print(cfg.STEM)")
G="../claude_shared/gltf_venv/bin/python -W ignore"
HS=$R/output/xeen_model_remake/heavyslot.sh
BL="$HS 8 /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1"
LV=$R/level_generation/creatures/lod_repair_claude/venv/bin/python
o=work/b_$tag; OUT=${2:-export/${stem}_$tag.glb}
$G scripts/swap_mp.py work/before/$stem.glb work/$tag.npz ${o}_lod0.glb 2>&1 | grep -v Unexpected
$BL --python scripts/build_lods.py -- "$here/${o}_lod0.glb" "$here/${o}_lods.glb" 2>&1 </dev/null | grep -E "LOD triangles|PROTECTED|Error|Traceback"
$G scripts/carry_variants.py ${o}_lods.glb 2>&1 | grep -v Unexpected
$LV lodrepair/scripts/strip_lod_materials.py ${o}_lods.glb ${o}_prelod.glb | tail -1
LOD_REPAIR_RUN=$tag LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 $HS 8 $LV lodrepair/scripts/repair.py --world xeen \
  --source "$here/${o}_prelod.glb" $stem | tail -3
step=$($LV -c 'import json,sys; r=json.load(open(sys.argv[1])); assert r["passed"], r; print(r["chosen"])' lodrepair/work/$tag/$stem/result.json)
echo "FAR LOD step $step"
$LV lodrepair/scripts/verify_far_only.py lodrepair/work/$tag/$stem/installed.glb lodrepair/work/$tag/$stem/$step.glb | tail -1
cp lodrepair/work/$tag/$stem/$step.glb $OUT
python3 "$R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" $OUT | tail -1
$G scripts/uv_escape.py work/before/$stem.glb $OUT 2>&1 | grep -v Unexpected | head -3
python3 ../hh_cerberus_reduce_mr/scripts/glb_info.py $OUT | grep -E "NODE|openyamm"
ls -la $OUT
