#!/usr/bin/env bash
# Annihilator runtime GLB: compose -> grade -> lights back -> gutter fill (last step on every map) -> ramps -> export
# -> prepare -> LOD1 (tools/build_actor_lods.py via scripts/lods_wrap.py) -> shadow tuck -> skin annihilator_a (region
# ramps) -> emission (the lights) -> far LODs (LOD_PLAYBOOK.md ladder, project copy of lod_repair_claude/scripts in
# lodrepair/) -> far emission maps from the far masks -> winding check.
# --install: tools/install_model.py --world xeen. Usage: TOK=<lease token> scripts/build_runtime.sh [--install] [--ladder <spec>]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
install=0; ladder=fallback
while [[ $# -gt 0 ]]; do case "$1" in --install) install=1; shift;; --ladder) ladder=$2; shift 2;; *) exit 2;; esac; done
python3 scripts/compose.py
python3 ../claude_shared/grade_basecolor.py --ao textures/annihilator_ao_2k.png --fine 1.0 --local 0.3 \
  --ao-strength 0.5 --contrast 1.06 --saturation 1.15 textures/annihilator_basecolor.png
python3 scripts/keep_procedural.py
python3 ../claude_shared/gutter_fill.py texturing/annihilator_upload.glb textures/annihilator_basecolor_graded.png \
  textures/annihilator_region_mask.png textures/annihilator_normal_1k.png textures/annihilator_mr_1k.png \
  textures/annihilator_emission_rgb.png --in-place
python3 scripts/tier_ramps.py > /dev/null
scripts/step.sh export_glb.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_annihilator_lod0.glb export/xeen_annihilator_runtime_lod0.glb
scripts/step.sh lods_wrap.py "$here/export/xeen_annihilator_runtime_lod0.glb" "$here/export/xeen_annihilator_lods.glb" \
  --mesh-node Annihilator
python3 scripts/shrink_shadow_lods.py export/xeen_annihilator_lods.glb export/xeen_annihilator_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_annihilator_lods_shadowfix.glb export/xeen_annihilator_skin.glb \
  textures/annihilator_ramps.json --extra Annihilator pbr.metallicFactor=0
python3 scripts/emission_rgb.py export/xeen_annihilator_skin.glb export/xeen_annihilator_prelod.glb \
  --material Annihilator --image textures/annihilator_emission_rgb.png --strength 0.9 --pulse 0.15,2.0
rm -f export/xeen_annihilator_lods.geometry.glb
LV=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python
TOK=$TOK LOD_REPAIR_RUN=mech LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 "$repo/output/xeen_model_remake/heavyslot.sh" 16 \
  $LV lodrepair/scripts/repair.py --ladder "$ladder" --source export/xeen_annihilator_prelod.glb xeen_annihilator | tail -3
step=$($LV -c "import json;print(json.load(open('lodrepair/work/mech/xeen_annihilator/result.json'))['chosen'])")
$LV lodrepair/scripts/verify_far_only.py lodrepair/work/mech/xeen_annihilator/installed.glb \
  lodrepair/work/mech/xeen_annihilator/$step.glb | tail -1
python3 scripts/far_emission.py lodrepair/work/mech/xeen_annihilator/$step.glb export/xeen_annihilator.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_annihilator.glb | tail -1
if [[ $install == 1 ]]; then
  python3 "$repo/tools/install_model.py" export/xeen_annihilator.glb --world xeen
fi
ls -la export/xeen_annihilator.glb
