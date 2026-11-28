#!/usr/bin/env bash
# Gloamer runtime GLBs (after scripts/post_uv.py): compose -> grade -> gutter fill (last step on every map) -> ramps ->
# body: export -> prepare -> LOD1 (tools/build_actor_lods.py) -> shadow tuck -> region variants -> far LODs (shared
# lod_repair_claude ladder, --world hesper) -> emission (pore mask on the skin, factor glow on the pore patches; far
# LODs keep none) -> source clips restored -> winding check; sac: own-UV maps resampled from the atlas -> material ->
# region variants -> emission -> winding check.
# H-66 (2026-11-25): the body layout is the repack of scripts/h66_repack.py (work/h66_charts.npz, sac charts dropped);
# scripts/h66_resample.py carries the Meshy paint and the AO to it before this script; the sac keeps the v1 atlas.
# Usage: scripts/build_runtime.sh [textures|body|sac|all]   (default all)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
what="${1:-all}"
S=../claude_shared
if [[ "$what" == all || "$what" == textures ]]; then
  python3 scripts/compose.py
  python3 $S/grade_basecolor.py --ao textures/gloamer_ao_2k_filled.png --fine 1.0 --local 0.3 \
    --ao-strength 0.5 --contrast 1.06 --saturation 1.15 textures/gloamer_basecolor.png
  python3 $S/gutter_fill.py work/h66_layout_gltf.npz textures/gloamer_basecolor_graded.png \
    textures/gloamer_region_mask.png textures/gloamer_normal_1k.png textures/gloamer_mr_1k.png \
    textures/gloamer_emission_mask.png --in-place
  # ramps map paint colours, not texels: the same paint keeps the v1 ramps (fitted with the sac region, later
  # strengthened through patch_ramps.py); tier_ramps.py would refit them on a body mask without the sac
  cp textures/v1/gloamer_ramps.json textures/gloamer_ramps.json
fi
repair=$repo/level_generation/creatures/lod_repair_claude
LV=$repair/venv/bin/python
heavy=("$repo/level_generation/projects/hesper_hive/tools/slot.sh" 16)
[[ -n ${NO_SLOT:-} ]] && heavy=()   # already inside a held slot (scripts/queue.sh)
# pore glow (linear), per tier: dim swamp green, yellow-green, bright lime (the old A/B/C pore strengths)
EMIT="gloamer_a=0.10,0.16,0.03 gloamer_b=0.30,0.42,0.06 gloamer_c=0.55,0.75,0.12"
colors=(); for c in $EMIT; do colors+=(--color "$c"); done
if [[ "$what" == all || "$what" == body ]]; then
  stem=hh_gloamer
  scripts/step.sh export_glb.py export/${stem}_lod0.glb
  python3 "$repo/tools/prepare_actor_glb.py" export/${stem}_lod0.glb export/${stem}_runtime_lod0.glb | tail -1
  scripts/step.sh lods_wrap.py "$here/export/${stem}_runtime_lod0.glb" "$here/export/${stem}_lods.glb" --mesh-node Gloamer
  MESH=Gloamer python3 scripts/shrink_shadow_lods.py export/${stem}_lods.glb export/${stem}_lods_shadowfix.glb > /dev/null
  python3 $S/region_variants.py export/${stem}_lods_shadowfix.glb export/${stem}_prelod.glb textures/gloamer_ramps.json \
    --extra GloamerSkin openyamm_specular=1 --extra GloamerSkin pbr.metallicFactor=0 \
    --extra GloamerPores openyamm_specular=0 --extra GloamerPores pbr.metallicFactor=0 | tail -1
  rm -f export/${stem}_lods.geometry.glb
  run=hesper_k7b_$stem
  repaired=$repair/work/$run/$stem
  LOD_REPAIR_RUN=$run LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 \
    "${heavy[@]}" "$LV" "$repair/scripts/repair.py" \
    --world hesper --source "$here/export/${stem}_prelod.glb" "$stem" | tail -3
  step=$("$LV" -c 'import json,sys; r=json.load(open(sys.argv[1])); assert r["accepted"], r; print(r["chosen"])' \
                "$repaired/result.json")
  "$LV" "$repair/scripts/verify_far_only.py" "$repaired/installed.glb" "$repaired/$step.glb" | tail -1
  python3 $S/emission.py "$repaired/$step.glb" export/${stem}.glb --material GloamerSkin \
    --mask textures/gloamer_emission_mask.png "${colors[@]}" --strength 1.0 --pulse 0.25,1.2 | tail -1
  python3 $S/emission.py export/${stem}.glb export/${stem}.glb --material GloamerPores "${colors[@]}" \
    --strength 1.0 --pulse 0.25,1.2 | tail -1
  python3 scripts/strip_far_emission.py export/${stem}.glb
  python3 scripts/restore_motion.py source/hes_gloamer.glb export/${stem}.glb
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${stem}.glb | tail -1
fi
if [[ "$what" == all || "$what" == sac ]]; then
  mkdir -p work/sac
  # the sac reads the v1 atlas (body + sac, before the H-66 body repack): its 512 maps are unchanged
  python3 scripts/attachment_maps.py work/sac_rest.npz work/Sac_atlas_uv.npz 512 work/sac sac \
    textures/v1/gloamer_basecolor_graded.png textures/v1/gloamer_normal_1k.png textures/v1/gloamer_mr_1k.png \
    textures/v1/gloamer_region_mask.png textures/v1/gloamer_emission_mask.png
  python3 scripts/att_material.py source/hes_gloamer_sac.glb work/sac/sac_material.glb GloamerSac_A \
    work/sac/gloamer_basecolor_graded_sac.png work/sac/gloamer_normal_1k_sac.png work/sac/gloamer_mr_1k_sac.png \
    work/sac/gloamer_region_mask_sac.png
  python3 "$repo/tools/prepare_actor_glb.py" work/sac/sac_material.glb work/sac/sac_prepared.glb | tail -1
  python3 - <<'EOF'
import json
c = json.load(open('textures/gloamer_ramps.json'))
c['materials'] = [dict(c['materials'][0], base='GloamerSac_A', prefix='GloamerSac', mask='gloamer_region_mask_sac.png')]
json.dump(c, open('work/sac/sac_ramps.json', 'w'))
EOF
  python3 $S/region_variants.py work/sac/sac_prepared.glb work/sac/sac_variants.glb work/sac/sac_ramps.json \
    --extra GloamerSac openyamm_specular=1 --extra GloamerSac pbr.metallicFactor=0 | tail -1
  python3 $S/emission.py work/sac/sac_variants.glb export/hh_gloamer_sac.glb --material GloamerSac \
    --mask work/sac/gloamer_emission_mask_sac.png "${colors[@]}" --strength 1.0 --pulse 0.25,1.2 | tail -1
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/hh_gloamer_sac.glb | tail -1
fi
ls -la export/hh_gloamer*.glb
