#!/usr/bin/env bash
# mpqem step -> runtime body candidate, the way xeen_archer_claude built the installed file after its LOD0:
# swap_mp (index buffer into the installed LOD0, every vertex attribute exact; old LODs and shadows dropped) ->
# tools/build_actor_lods.py (LOD1, provisional LOD2/3, shadow LODs) -> the archer's shrink_shadow_lods.py ->
# carry_variants.py -> lod_repair repair.py (LOD2/LOD3 ladder, far maps; lodrepair/) -> the archer's string_lods.py
# (bowstring copied into LOD1-3) -> check_winding -> same_clips (clips, skin, nodes, materials, images as installed).
# The installed clips already carry floor_fix --raise Death, so it is not re-run. Blender and the ladder go through the
# model-remake heavy slot (cap 8).  Usage: build_body.sh <work/mp_..npz> <out glb>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"; cd "$here"
npz=$1; out=$2; tag=$(basename "$npz" .npz); o=work/b_$tag
G="../claude_shared/gltf_venv/bin/python -W ignore"; A=../xeen_archer_claude/scripts; HS="$repo/output/xeen_model_remake/heavyslot.sh 8"
$G scripts/swap_mp.py work/before/xeen_archer.glb $npz ${o}_lod0.glb Archer 2>&1 | grep -v Unexpected
$HS /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$here/${o}_lod0.glb" "$here/${o}_lods.glb" --mesh-node Archer > ${o}_lods.log 2>&1
grep "LOD triangles" ${o}_lods.log
python3 $A/shrink_shadow_lods.py ${o}_lods.glb ${o}_sf.glb | tail -1
$G scripts/carry_variants.py ${o}_sf.glb 2>&1 | grep -v Unexpected
V=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python
rm -rf lodrepair/work/xeen_archer lodrepair/export/xeen_archer.glb
(cd lodrepair && LOD_REPAIR_PYTHON=$V LOD_RENDER_CULL=1 $HS $V scripts/repair.py --source "$here/${o}_sf.glb" --world xeen xeen_archer > "$here/${o}_repair.log" 2>&1)
tail -2 ${o}_repair.log
step=$(python3 -c "import json;print(json.load(open('lodrepair/work/xeen_archer/result.json'))['chosen'])")
$V lodrepair/scripts/verify_far_only.py lodrepair/work/xeen_archer/installed.glb lodrepair/work/xeen_archer/$step.glb | tail -1
cp lodrepair/work/xeen_archer/result.json ${o}_repair_result.json
python3 $A/string_lods.py lodrepair/export/xeen_archer.glb $out
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" $out | tail -1
$G scripts/same_clips.py work/before/xeen_archer.glb $out 2>&1 | grep -v Unexpected | tail -1
python3 scripts/glb_info.py $out | grep -E "NODE|openyamm" | cut -c1-200
