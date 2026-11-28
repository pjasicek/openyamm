#!/usr/bin/env bash
# Hound and Cerberus runtime GLBs: compose -> grade -> gutter fill (last step on every map) -> ramps -> per model:
# export -> prepare -> LOD1 (tools/build_actor_lods.py via scripts/lods_wrap.py) -> shadow tuck -> region variants ->
# far LODs (shared lod_repair_claude ladder against the explicit Hesper source) -> emission (ember mask on
# LOD0/LOD1, factor-only maw glow; far copies keep no emissive texture) -> winding check.
# Usage: scripts/build_runtime.sh [textures|hound|cerberus|all]   (default all)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
what="${1:-all}"
if [[ "$what" == all || "$what" == textures ]]; then
  python3 scripts/compose_hound.py
  python3 ../claude_shared/grade_basecolor.py --ao textures/hound_ao_2k.png --fine 1.0 --local 0.3 \
    --ao-strength 0.5 --contrast 1.06 --saturation 1.15 textures/hound_basecolor.png
  python3 ../claude_shared/gutter_fill.py texturing/hound_repacked_upload.glb textures/hound_basecolor_graded.png \
    textures/hound_region_mask.png textures/hound_normal_1k.png textures/hound_mr_1k.png \
    textures/hound_emission_mask.png --in-place
  python3 scripts/tier_ramps.py > /dev/null
fi
repair=$repo/level_generation/creatures/lod_repair_claude
LV=$repair/venv/bin/python
# emission colours (linear): ember orange per tier, white-gold on Three-Jaws; maw glow one colour
declare -A EMIT=(
  [hound]="hound_a=0.42,0.09,0.01 hound_b=0.55,0.14,0.01 hound_c=0.75,0.13,0.01 ashjaw=0.85,0.30,0.04"
  [cerberus]="cerberus=0.75,0.14,0.01 three_jaws=1.0,0.55,0.12"
)
for m in hound cerberus; do
  [[ "$what" == all || "$what" == "$m" ]] || continue
  if [[ $m == hound ]]; then blend=work/uv.blend; mat=HoundHide_A; pre=HoundHide; node=Hound
  else blend=work/cerberus.blend; mat=CerbHide_A; pre=CerbHide; node=Cerberus; fi
  stem=hh_$m
  scripts/step.sh export_glb.py $blend $mat export/${stem}_lod0.glb
  python3 "$repo/tools/prepare_actor_glb.py" export/${stem}_lod0.glb export/${stem}_runtime_lod0.glb | tail -1
  scripts/step.sh lods_wrap.py "$here/export/${stem}_runtime_lod0.glb" "$here/export/${stem}_lods.glb" --mesh-node $node
  MESH=$node python3 scripts/shrink_shadow_lods.py export/${stem}_lods.glb export/${stem}_lods_shadowfix.glb > /dev/null
  python3 ../claude_shared/region_variants.py export/${stem}_lods_shadowfix.glb export/${stem}_prelod.glb \
    textures/${m}_ramps.json --extra $pre openyamm_specular=0 --extra $pre pbr.metallicFactor=0 | tail -1
  rm -f export/${stem}_lods.geometry.glb
  run=hesper_$stem
  repaired=$repair/work/$run/$stem
  LOD_REPAIR_RUN=$run LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 \
    "$repo/level_generation/projects/hesper_hive/tools/slot.sh" 16 "$LV" "$repair/scripts/repair.py" \
    --world hesper --source "$here/export/${stem}_prelod.glb" "$stem" | tail -3
  step=$("$LV" -c 'import json,sys; result=json.load(open(sys.argv[1])); assert result["accepted"], result; print(result["chosen"])' \
                "$repaired/result.json")
  "$LV" "$repair/scripts/verify_far_only.py" "$repaired/installed.glb" "$repaired/$step.glb" | tail -1
  colors=(); for c in ${EMIT[$m]}; do colors+=(--color "$c"); done
  python3 ../claude_shared/emission.py "$repaired/$step.glb" export/${stem}.glb --material $pre \
    --mask textures/hound_emission_mask.png "${colors[@]}" --strength 1.0 --pulse 0.2,2.4 | tail -1
  python3 ../claude_shared/emission.py export/${stem}.glb export/${stem}.glb --material MawGlow \
    --color 1.0,0.16,0.01 --strength 1.0 | tail -1
  python3 scripts/strip_far_emission.py export/${stem}.glb
  python3 scripts/restore_motion.py export/${stem}.glb
  python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${stem}.glb | tail -1
  ls -la export/${stem}.glb
done
