#!/usr/bin/env bash
# Jester runtime GLBs from the gated master (the ninja's route): grade (body and head sets) -> tier ramps
# -> gutter fill (last step on every map) -> clips synced into the UV master (rig_v5 -> rig_v6) -> export (+ the three
# juggling balls) -> prepare -> LODs -> skins xjst_a (Mad Fool, opaque) / xjst_p (Polter-Fool: pale, BLEND at ALPHA_P)
# -> head material merged into the body (export/xeen_jester_merged.glb; the LOD2/3 repair runs on this one) ->
# finish_blend.py (primitives split per forearm and ball, body triangles ordered, shadow LODs dropped) -> winding.
# Usage: TOK=<lease token> scripts/build_runtime.sh            (then lodrepair, scripts/finish.sh [--install])
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
ALPHA_P=${ALPHA_P:-0.5}   # in-game review 1: 0.62 read nearly opaque
for pre in jester jester_head; do
  python3 ../claude_shared/grade_basecolor.py --ao textures/${pre}_ao_1k.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.06 --saturation 1.10 textures/${pre}_basecolor.png | tail -1
done
python3 scripts/tier_ramps_jester.py | cut -c1-600
python3 ../claude_shared/gutter_fill.py work/uv_body_balls.npz textures/jester_basecolor_graded.png textures/jester_region_mask.png \
  textures/jester_normal_1k.png textures/jester_mr_1k.png --in-place | tail -1
python3 ../claude_shared/gutter_fill.py work/uv_head.npz textures/jester_head_basecolor_graded.png \
  textures/jester_head_region_mask.png textures/jester_head_normal_1k.png textures/jester_head_mr_1k.png --in-place | tail -1
[ -f work/rig_v6.blend ] || cp work/uv_v2.blend work/rig_v6.blend
scripts/step.sh sync_actions.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
scripts/step.sh export_runtime.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_jester_lod0.glb export/xeen_jester_runtime_lod0.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec \
  --threads 4 --python-exit-code 1 --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_jester_runtime_lod0.glb" \
  "$here/export/xeen_jester_lods.glb" --mesh-node Jester > logs/build_actor_lods.log 2>&1
grep "LOD triangles" logs/build_actor_lods.log
B="[1,1,1,$ALPHA_P]"
python3 ../claude_shared/region_variants.py export/xeen_jester_lods.glb export/xeen_jester_variants.glb \
  textures/jester_ramps.json --extra Jester openyamm_specular=0 --extra Jester pbr.metallicFactor=0 \
  --extra Jester material.doubleSided=false \
  --extra Jester_P material.alphaMode='"BLEND"' --extra JesterHead_P material.alphaMode='"BLEND"' \
  --extra Jester_P pbr.baseColorFactor="$B" --extra JesterHead_P pbr.baseColorFactor="$B"
python3 "$repo/tools/merge_head_material.py" export/xeen_jester_variants.glb export/xeen_jester_merged.glb
ls -la export/xeen_jester_merged.glb
