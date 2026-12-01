#!/usr/bin/env bash
# Ogre runtime GLB from the gated master (the giant's build_runtime.sh without props): grade (body and head sets) ->
# region masks + tier ramps -> gutter fill (last step on every map) -> clips synced into the UV master (rig_v5 -> rig_v6)
# -> export -> prepare -> LODs -> shadow fix -> skins ogre_a/b/c/chieftain (four regions) -> head material merged into
# the body (one draw) -> winding check. --install: tools/install_model.py --world xeen.
# Blender steps go through scripts/step.sh (heavy slots). Far LODs: the LOD playbook ladder afterwards.
# Usage: TOK=<lease token> scripts/build_runtime.sh [--install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
for pre in ogre ogre_head; do
  python3 ../claude_shared/grade_basecolor.py --ao textures/${pre}_ao_1k.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.04 --saturation 1.05 textures/${pre}_basecolor.png | tail -1
done
python3 scripts/tier_ramps_ogre.py | cut -c1-400
python3 ../claude_shared/gutter_fill.py work/uv_body.npz textures/ogre_basecolor_graded.png textures/ogre_region_mask.png \
  textures/ogre_normal_1k.png textures/ogre_mr_1k.png --in-place | tail -1
python3 ../claude_shared/gutter_fill.py work/uv_head.npz textures/ogre_head_basecolor_graded.png \
  textures/ogre_head_region_mask.png textures/ogre_head_normal_1k.png textures/ogre_head_mr_1k.png --in-place | tail -1
scripts/step.sh sync_actions.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
scripts/step.sh export_runtime.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_ogre_lod0.glb export/xeen_ogre_runtime_lod0.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec \
  --threads 4 --python-exit-code 1 --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_ogre_runtime_lod0.glb" \
  "$here/export/xeen_ogre_lods.glb" --mesh-node Ogre > logs/build_actor_lods.log 2>&1
grep "LOD triangles" logs/build_actor_lods.log
python3 scripts/shrink_shadow_lods.py export/xeen_ogre_lods.glb export/xeen_ogre_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_ogre_lods_shadowfix.glb export/xeen_ogre_variants.glb \
  textures/ogre_ramps.json --extra Ogre openyamm_specular=0 --extra Ogre pbr.metallicFactor=0
python3 "$repo/tools/merge_head_material.py" export/xeen_ogre_variants.glb export/xeen_ogre.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_ogre.glb | tail -1
if [[ "${1:-}" == "--install" ]]; then
  python3 "$repo/tools/install_model.py" export/xeen_ogre.glb --world xeen
fi
ls -la export/xeen_ogre.glb
