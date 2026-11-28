#!/usr/bin/env bash
# Acid crawler runtime GLBs (after scripts/post_uv.py): compose -> grade -> gutter fill (last step on every map) -> ramps ->
# body: export -> prepare -> LOD1 (tools/build_actor_lods.py) -> shadow tuck -> region variants -> far LODs (shared
# lod_repair_claude ladder, --world hesper) -> emission (acid mask; far LODs keep none) -> source clips restored -> winding check; attachments (pods, three sac pairs): own-UV maps
# resampled from the atlas -> material -> region variants -> emission -> winding check.
# Usage: scripts/build_runtime.sh [textures|body|att|all]   (default all)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
what="${1:-all}"
S=../claude_shared
if [[ "$what" == all || "$what" == textures ]]; then
  python3 scripts/compose.py
  python3 $S/grade_basecolor.py --ao textures/crawler_ao_2k_filled.png --fine 1.0 --local 0.3 \
    --ao-strength 0.5 --contrast 1.06 --saturation 1.15 textures/crawler_basecolor.png
  python3 $S/gutter_fill.py texturing/crawler_upload.glb textures/crawler_basecolor_graded.png \
    textures/crawler_region_mask.png textures/crawler_normal_1k.png textures/crawler_mr_1k.png \
    textures/crawler_emission_mask.png --in-place
  python3 scripts/tier_ramps.py > /dev/null
fi
repair=$repo/level_generation/creatures/lod_repair_claude
LV=$repair/venv/bin/python
heavy=("$repo/level_generation/projects/hesper_hive/tools/slot.sh" 16)
[[ -n ${NO_SLOT:-} ]] && heavy=()   # already inside a held slot (scripts/queue.sh)
# acid glow (linear), per tier: green, yellow-green bile, bright lime
EMIT="crawler_a=0.25,0.60,0.06 crawler_b=0.50,0.55,0.04 crawler_c=0.40,0.80,0.06"
colors=(); for c in $EMIT; do colors+=(--color "$c"); done
if [[ "$what" == all || "$what" == body ]]; then
  stem=hh_crawler
  scripts/step.sh export_glb.py export/${stem}_lod0.glb
  python3 "$repo/tools/prepare_actor_glb.py" export/${stem}_lod0.glb export/${stem}_runtime_lod0.glb | tail -1
  scripts/step.sh lods_wrap.py "$here/export/${stem}_runtime_lod0.glb" "$here/export/${stem}_lods.glb" --mesh-node Crawler
  MESH=Crawler python3 scripts/shrink_shadow_lods.py export/${stem}_lods.glb export/${stem}_lods_shadowfix.glb > /dev/null
  python3 $S/region_variants.py export/${stem}_lods_shadowfix.glb export/${stem}_prelod.glb textures/crawler_ramps.json \
    --extra Crawler openyamm_specular=0 --extra Crawler pbr.metallicFactor=0 | tail -1
  rm -f export/${stem}_lods.geometry.glb
  run=hesper_k7b_$stem
  repaired=$repair/work/$run/$stem
  LOD_REPAIR_RUN=$run LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 \
    "${heavy[@]}" "$LV" "$repair/scripts/repair.py" \
    --world hesper --source "$here/export/${stem}_prelod.glb" "$stem" | tail -3
  step=$("$LV" -c 'import json,sys; r=json.load(open(sys.argv[1])); assert r["accepted"], r; print(r["chosen"])' \
                "$repaired/result.json")
  "$LV" "$repair/scripts/verify_far_only.py" "$repaired/installed.glb" "$repaired/$step.glb" | tail -1
  python3 $S/emission.py "$repaired/$step.glb" export/${stem}.glb --material Crawler \
    --mask textures/crawler_emission_mask.png "${colors[@]}" --strength 1.0 --pulse 0.2,2.5 | tail -1
  python3 scripts/strip_far_emission.py export/${stem}.glb
  python3 scripts/restore_motion.py source/hes_crawler.glb export/${stem}.glb
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${stem}.glb | tail -1
fi
if [[ "$what" == all || "$what" == att ]]; then
  for node in Pods Sacs_F Sacs_M Sacs_R; do
    low=$(echo $node | tr 'A-Z' 'a-z'); src=source/hes_crawler_${low}.glb; d=work/att/$low; mkdir -p $d
    python3 scripts/attachment_maps.py work/att_${node}.npz work/${node}_atlas_uv.npz 512 $d att \
      textures/crawler_basecolor_graded.png textures/crawler_normal_1k.png textures/crawler_mr_1k.png \
      textures/crawler_region_mask.png textures/crawler_emission_mask.png
    python3 scripts/att_material.py $src $d/material.glb Crawler_Att_A $d/crawler_basecolor_graded_att.png \
      $d/crawler_normal_1k_att.png $d/crawler_mr_1k_att.png $d/crawler_region_mask_att.png
    python3 "$repo/tools/prepare_actor_glb.py" $d/material.glb $d/prepared.glb | tail -1
    python3 -c "
import json, sys
c = json.load(open('textures/crawler_ramps.json'))
c['materials'] = [dict(c['materials'][0], base='Crawler_Att_A', prefix='Crawler_Att', mask='crawler_region_mask_att.png')]
json.dump(c, open(sys.argv[1] + '/ramps.json', 'w'))" $d
    python3 $S/region_variants.py $d/prepared.glb $d/variants.glb $d/ramps.json \
      --extra Crawler_Att openyamm_specular=0 --extra Crawler_Att pbr.metallicFactor=0 | tail -1
    python3 $S/emission.py $d/variants.glb export/hh_crawler_${low}.glb --material Crawler_Att \
      --mask $d/crawler_emission_mask_att.png "${colors[@]}" --strength 1.0 --pulse 0.2,2.5 | tail -1
    python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/hh_crawler_${low}.glb | tail -1
  done
fi
ls -la export/hh_crawler*.glb
