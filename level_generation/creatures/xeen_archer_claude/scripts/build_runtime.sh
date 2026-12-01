#!/usr/bin/env bash
# Evil Archer runtime GLBs from the gated master (xeen_sorc_claude's texture route + mm7_m154_claude's bow route):
# compose (sets, region mask, swatches; the cape's tiled leather) -> grade (body and head sets) -> tier ramps -> gutter fill (last step on every
# map) -> hood (make_hood.py) and cape (make_cape.py) -> clips synced into the UV master (rig_v5 -> rig_v6, bow bones added) -> export ->
# prepare -> LODs -> shadow fix -> skins xarch_a/b/c (three regions) -> bow, arrow, hood and the two cape pieces split into attachments ->
# head material merged into the body (one draw) -> winding check. --install: tools/install_model.py --world xeen.
# Far LODs: LOD playbook ladder afterwards (lodrepair/). Blender steps go through scripts/step.sh (heavy slot).
# Usage: scripts/build_runtime.sh [--install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
S() { scripts/step.sh "$@" || exit 1; }
python3 scripts/compose_archer.py
for pre in archer archer_head; do
  python3 ../claude_shared/grade_basecolor.py --ao textures/${pre}_ao_1k.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.06 --saturation 1.1 textures/${pre}_basecolor.png | tail -1
done
python3 scripts/compose_cape.py
python3 scripts/tier_ramps_archer.py | cut -c1-300
python3 ../claude_shared/gutter_fill.py work/uv_body.npz textures/archer_basecolor_graded.png textures/archer_region_mask.png \
  textures/archer_normal_1k.png textures/archer_mr_1k.png --in-place | tail -1
python3 ../claude_shared/gutter_fill.py work/uv_head.npz textures/archer_head_basecolor_graded.png \
  textures/archer_head_normal_1k.png textures/archer_head_mr_1k.png --in-place | tail -1
S make_hood.py "$here/work/rig_v5.blend"
[ -f work/cape.blend ] || S make_cape.py "$here/work/rig_v5.blend"
[ -f work/rig_v6.blend ] || cp work/uv_v1.blend work/rig_v6.blend
BONES_ONLY=1 S bow_tracks.py "$here/work/rig_v6.blend" "$here/work/rig_v6.blend"
BONES_ONLY=1 S cape_tracks.py "$here/work/rig_v6.blend" "$here/work/rig_v6.blend"
S sync_actions.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
S export_runtime.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_archer_lod0.glb export/xeen_archer_runtime_lod0.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_archer_runtime_lod0.glb" \
  "$here/export/xeen_archer_lods.glb" --mesh-node Archer > logs/build_actor_lods.log 2>&1
grep "LOD triangles" logs/build_actor_lods.log
python3 scripts/shrink_shadow_lods.py export/xeen_archer_lods.glb export/xeen_archer_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_archer_lods_shadowfix.glb export/xeen_archer.glb textures/archer_ramps.json \
  --extra Archer openyamm_specular=0 --extra Archer pbr.metallicFactor=0 \
  --extra Bow openyamm_specular=0.4 --extra Bow pbr.metallicFactor=0 \
  --extra Arrow openyamm_specular=0.4 --extra Arrow pbr.metallicFactor=0 \
  --extra Cape openyamm_specular=0 --extra Cape pbr.metallicFactor=0
for J in Bow Arrow Hood CapeTop CapeLow; do
  python3 "$repo/tools/split_attachment.py" export/xeen_archer.glb --joint $J --body export/xeen_archer.glb \
    --attachment export/xeen_archer_$(echo $J | tr A-Z a-z).glb
done
python3 "$repo/tools/merge_head_material.py" export/xeen_archer.glb export/xeen_archer.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_archer.glb | tail -1
rm -f export/xeen_archer_lods.geometry.glb
if [[ "${1:-}" == "--install" ]]; then
  for f in xeen_archer xeen_archer_bow xeen_archer_arrow xeen_archer_hood xeen_archer_capetop xeen_archer_capelow; do
    python3 "$repo/tools/install_model.py" export/$f.glb --world xeen
  done
fi
ls -la export/xeen_archer*.glb
