#!/usr/bin/env bash
# Picked mpqem step -> finished export, the toad project's runtime order with only LOD0 replaced:
#   swap_mp.py (index buffers into the installed LOD0; every vertex attribute, the Mouth primitive, the Tongue node, skins,
#   clips, materials and variants exact) -> build_lods.py (tools/build_actor_lods.py LOD1 50 %, floor/top/corpse contact
#   protected) -> the toad's shrink_shadow_lods.py -> carry_variants.py -> lod_repair_claude repair.py (LOD2/LOD3 at 0.31/0.155,
#   the installed far counts; run kept in lodrep/) -> prune_materials.py -> verify_far_only.py -> winding check. (build_actor_lods also leaves a *.geometry.glb in work/.)
# Usage: scripts/build_mp.sh <mp npz under work/, e.g. mp_c3_r50>  -> export/xeen_toad.glb
set -euo pipefail
tag=$1; here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"; cd "$here"
HS=$repo/output/xeen_model_remake/heavyslot.sh
G="../claude_shared/gltf_venv/bin/python -W ignore"
BL="$HS 8 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
repair=$repo/level_generation/creatures/lod_repair_claude; LV=$repair/venv/bin/python
o=work/b_$tag
MP_NODE=Toad $G scripts/swap_mp.py work/before/xeen_toad.glb work/$tag.npz ${o}_lod0.glb 2>&1 | grep -v Unexpected
LOD_NODE=Toad SOLE=0.006 TOP=0.004 LIE=0.01 $BL --disable-autoexec --python scripts/build_lods.py -- "$here/${o}_lod0.glb" "$here/${o}_lods.glb" 2>&1 </dev/null | grep -E "LOD triangles|PROTECTED|Error"
python3 ../xeen_toad_claude/scripts/shrink_shadow_lods.py ${o}_lods.glb ${o}_sf.glb | tail -1
python3 scripts/carry_variants.py ${o}_sf.glb
run=$here/lodrep
LOD_REPAIR_RUN=$run LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 $HS 8 "$LV" "$repair/scripts/repair.py" \
  --world xeen --ladder "${LADDER:-0.31/0.155}" --source "$here/${o}_sf.glb" xeen_toad | tail -3
step=$("$LV" -c 'import json,sys; r=json.load(open(sys.argv[1])); assert r["accepted"], r; print(r["chosen"])' "$run/xeen_toad/result.json")
"$LV" "$repair/scripts/verify_far_only.py" "$run/xeen_toad/installed.glb" "$run/xeen_toad/$step.glb" | tail -1
cp "$run/xeen_toad/$step.glb" export/xeen_toad.glb
# the remake_b far-variant copies (Toad_A_LOD2_xstk_b ...) are replaced by repair.py's own (Toad_A_xstk_b_LOD2): drop the stale ones
python3 scripts/prune_materials.py export/xeen_toad.glb
"$repair/venv/bin/python" scripts/same_base.py work/before/xeen_toad.glb export/xeen_toad.glb 2>&1 | grep -v RuntimeWarning
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_toad.glb | tail -1
python3 scripts/glb_meshes.py export/xeen_toad.glb | grep -E "^node|openyamm"
ls -la export/xeen_toad.glb
