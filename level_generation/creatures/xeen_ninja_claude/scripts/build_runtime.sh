#!/usr/bin/env bash
# Ninja runtime GLBs from the gated master (the sorceress's route + bar1's sword attachment): grade (body and head sets)
# -> tier ramps -> gutter fill (last step on every map) -> clips synced into the UV master (rig_v5 -> rig_v6) -> export
# (+ sword bone and mesh) -> prepare -> LODs -> shadow fix -> skins xnin_a/b/c/d/m (regions: blue suit, black
# under-layers, on body and head) -> sword split into xeen_ninja_sword.glb -> head material merged into the body (one
# draw) -> winding check. --install: tools/install_model.py --world xeen (body and sword).
# Usage: TOK=<lease token> scripts/build_runtime.sh [--install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
for pre in ninja ninja_head; do
  python3 ../claude_shared/grade_basecolor.py --ao textures/${pre}_ao_1k.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.06 --saturation 1.10 textures/${pre}_basecolor.png | tail -1
done
python3 scripts/tier_ramps_ninja.py | cut -c1-400
python3 ../claude_shared/gutter_fill.py work/uv_body.npz textures/ninja_basecolor_graded.png textures/ninja_region_mask.png \
  textures/ninja_normal_1k.png textures/ninja_mr_1k.png --in-place | tail -1
python3 ../claude_shared/gutter_fill.py work/uv_head.npz textures/ninja_head_basecolor_graded.png \
  textures/ninja_head_region_mask.png textures/ninja_head_normal_1k.png textures/ninja_head_mr_1k.png --in-place | tail -1
[ -f work/rig_v6.blend ] || cp work/uv_v2.blend work/rig_v6.blend
scripts/step.sh sync_weights.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
scripts/step.sh sync_actions.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
scripts/step.sh export_runtime.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_ninja_lod0.glb export/xeen_ninja_runtime_lod0.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec \
  --threads 4 --python-exit-code 1 --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_ninja_runtime_lod0.glb" \
  "$here/export/xeen_ninja_lods.glb" --mesh-node Ninja > logs/build_actor_lods.log 2>&1
grep "LOD triangles" logs/build_actor_lods.log
python3 scripts/shrink_shadow_lods.py export/xeen_ninja_lods.glb export/xeen_ninja_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_ninja_lods_shadowfix.glb export/xeen_ninja_variants.glb \
  textures/ninja_ramps.json --extra Ninja_ openyamm_specular=0 --extra NinjaHead openyamm_specular=0 --extra Ninja pbr.metallicFactor=0 \
  --extra NinjaSword openyamm_specular=1 --extra NinjaSword openyamm_specular_mask=true
python3 "$repo/tools/split_attachment.py" export/xeen_ninja_variants.glb --joint Sword --body export/xeen_ninja_split.glb \
  --attachment export/xeen_ninja_sword.glb
python3 "$repo/tools/merge_head_material.py" export/xeen_ninja_split.glb export/xeen_ninja.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_ninja.glb | tail -1
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_ninja_sword.glb | tail -1
if [[ "${1:-}" == "--install" ]]; then
  python3 "$repo/tools/install_model.py" export/xeen_ninja.glb --world xeen
  python3 "$repo/tools/install_model.py" export/xeen_ninja_sword.glb --world xeen
fi
ls -la export/xeen_ninja.glb export/xeen_ninja_sword.glb
