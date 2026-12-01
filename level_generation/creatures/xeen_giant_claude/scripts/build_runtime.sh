#!/usr/bin/env bash
# Giant runtime GLBs from the gated master: grade (body and head sets) -> region masks + tier ramps -> gutter fill
# (last step on every map) -> clips synced into the UV master (rig_v5 -> rig_v6) -> export -> prepare -> LODs ->
# shadow fix -> skins giant_b/c/e/f (four regions) -> both hooks split into attachments -> head material merged into the
# body (one draw) -> winding check. --install: tools/install_model.py --world xeen (body and both hooks).
# Blender steps go through scripts/step.sh (heavy slots). Far LODs: LOD playbook ladder afterwards if needed.
# Usage: TOK=<lease token> scripts/build_runtime.sh [--install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
for pre in giant giant_head; do
  python3 ../claude_shared/grade_basecolor.py --ao textures/${pre}_ao_1k.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.04 --saturation 1.05 textures/${pre}_basecolor.png | tail -1
done
python3 scripts/tier_ramps_giant.py | cut -c1-400
python3 ../claude_shared/gutter_fill.py work/uv_body.npz textures/giant_basecolor_graded.png textures/giant_region_mask.png \
  textures/giant_normal_1k.png textures/giant_mr_1k.png --in-place | tail -1
python3 ../claude_shared/gutter_fill.py work/uv_head.npz textures/giant_head_basecolor_graded.png \
  textures/giant_head_region_mask.png textures/giant_head_normal_1k.png textures/giant_head_mr_1k.png --in-place | tail -1
scripts/step.sh sync_actions.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
scripts/step.sh export_runtime.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_giant_lod0.glb export/xeen_giant_runtime_lod0.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec \
  --threads 4 --python-exit-code 1 --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_giant_runtime_lod0.glb" \
  "$here/export/xeen_giant_lods.glb" --mesh-node Giant > logs/build_actor_lods.log 2>&1
grep "LOD triangles" logs/build_actor_lods.log
python3 scripts/shrink_shadow_lods.py export/xeen_giant_lods.glb export/xeen_giant_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_giant_lods_shadowfix.glb export/xeen_giant_variants.glb \
  textures/giant_ramps.json --extra Giant openyamm_specular=0 --extra Giant pbr.metallicFactor=0 \
  --extra Hook openyamm_specular=0.4 --extra Hook pbr.metallicFactor=0
python3 "$repo/tools/split_attachment.py" export/xeen_giant_variants.glb --joint HookR --body export/xeen_giant_split.glb \
  --attachment export/xeen_giant_hook_r.glb
python3 "$repo/tools/split_attachment.py" export/xeen_giant_split.glb --joint HookL --body export/xeen_giant_split.glb \
  --attachment export/xeen_giant_hook_l.glb
python3 "$repo/tools/merge_head_material.py" export/xeen_giant_split.glb export/xeen_giant.glb
for f in export/xeen_giant.glb export/xeen_giant_hook_r.glb export/xeen_giant_hook_l.glb; do
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" $f | tail -1
done
if [[ "${1:-}" == "--install" ]]; then
  for f in xeen_giant xeen_giant_hook_r xeen_giant_hook_l; do
    python3 "$repo/tools/install_model.py" export/$f.glb --world xeen
  done
fi
ls -la export/xeen_giant.glb export/xeen_giant_hook_r.glb export/xeen_giant_hook_l.glb
