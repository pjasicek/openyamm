#!/usr/bin/env bash
# Orc runtime GLBs from the gated master (adapted from the sorceress): grade (body and head sets) -> tier ramps ->
# gutter fill (last step on every map) -> clips synced into the UV master (rig_v5 -> rig_v6) -> export (body + props)
# -> prepare -> LODs -> shadow fix -> skins orc_* (regions: leotard, helmet, skin, gloves) -> props split into
# attachments (spear, sword, staff, shield, skull helm) -> head material merged into the body (one draw) -> winding.
# --install: tools/install_model.py --world xeen. Far LODs: LOD playbook ladder afterwards (lodrepair/).
# Usage: TOK=<lease token> scripts/build_runtime.sh [--install]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
for pre in orc orc_head; do
  python3 ../claude_shared/grade_basecolor.py --ao textures/${pre}_ao_1k.png --fine 1.0 --local 0.3 --ao-strength 0.5 \
    --contrast 1.06 --saturation 1.15 textures/${pre}_basecolor.png | tail -1
done
python3 scripts/tier_ramps_orc.py | cut -c1-400
python3 ../claude_shared/gutter_fill.py work/uv_body.npz textures/orc_basecolor_graded.png textures/orc_region_mask.png \
  textures/orc_normal_1k.png textures/orc_mr_1k.png --in-place | tail -1
python3 ../claude_shared/gutter_fill.py work/uv_head.npz textures/orc_head_basecolor_graded.png textures/orc_head_region_mask.png \
  textures/orc_head_normal_1k.png textures/orc_head_mr_1k.png --in-place | tail -1
scripts/step.sh sync_actions.py "$here/work/rig_v5.blend" "$here/work/rig_v6.blend"
scripts/step.sh export_runtime.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_orc_lod0.glb export/xeen_orc_runtime_lod0.glb
"$repo/output/xeen_model_remake/heavyslot.sh" 16 /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 \
  --python-exit-code 1 --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_orc_runtime_lod0.glb" \
  "$here/export/xeen_orc_lods.glb" --mesh-node Orc > logs/build_actor_lods.log 2>&1
grep "LOD triangles" logs/build_actor_lods.log
python3 scripts/shrink_shadow_lods.py export/xeen_orc_lods.glb export/xeen_orc_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_orc_lods_shadowfix.glb export/xeen_orc_variants.glb \
  textures/orc_ramps.json --extra Orc openyamm_specular=0 --extra Orc pbr.metallicFactor=0 \
  --extra Spear openyamm_specular=0.3 --extra Spear pbr.metallicFactor=0 --extra Sword openyamm_specular=0.5 \
  --extra Sword pbr.metallicFactor=0 --extra Staff openyamm_specular=0.2 --extra Staff pbr.metallicFactor=0 \
  --extra Shield openyamm_specular=0.5 --extra Shield pbr.metallicFactor=0 --extra Helm openyamm_specular=0.2 \
  --extra Helm pbr.metallicFactor=0
cp export/xeen_orc_variants.glb export/xeen_orc_split.glb
for j in Spear Sword Staff Shield Helm; do
  low=$(echo $j | tr A-Z a-z)
  python3 "$repo/tools/split_attachment.py" export/xeen_orc_split.glb --joint $j --body export/xeen_orc_split.glb \
    --attachment export/xeen_orc_$low.glb
done
python3 ../claude_shared/emission.py export/xeen_orc_staff.glb export/xeen_orc_staff.glb --material Staff \
  --mask textures/props/staff_emission_mask.png --color 0.45,0.85,1.0 --strength 1.4 --pulse 0.2,2.2
python3 "$repo/tools/merge_head_material.py" export/xeen_orc_split.glb export/xeen_orc.glb
for f in export/xeen_orc.glb export/xeen_orc_{spear,sword,staff,shield,helm}.glb; do
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$f" | tail -1
done
if [[ "${1:-}" == "--install" ]]; then
  for name in xeen_orc xeen_orc_spear xeen_orc_sword xeen_orc_staff xeen_orc_shield xeen_orc_helm; do
    python3 "$repo/tools/install_model.py" "export/$name.glb" --world xeen
  done
fi
ls -la export/xeen_orc*.glb
