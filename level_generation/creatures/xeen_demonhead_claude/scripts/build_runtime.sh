#!/usr/bin/env bash
# Demon head runtime GLB: compose -> grade -> procedural eye texels back -> gutter fill (last step on every map) ->
# ramps -> export -> prepare -> LODs -> shadow tuck -> skins xdh_demon / xdh_devil (region ramps, specular and
# metallic 0) -> eye emission per skin (grey mask, colour per variant) -> far LODs (LOD_PLAYBOOK.md ladder, project
# copy of lod_repair_claude/scripts in lodrepair/; it transfers the emission mask too) -> winding check.
# --install: tools/install_model.py --world xeen. Usage: TOK=<lease token> scripts/build_runtime.sh [--install]
# Run it under output/xeen_model_remake/heavyslot.sh 16 (Blender LOD builds).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
python3 scripts/compose.py
python3 ../claude_shared/grade_basecolor.py --ao textures/demonhead_ao_2k.png --fine 1.0 --local 0.3 \
  --ao-strength 0.5 --contrast 1.06 --saturation 1.15 textures/demonhead_basecolor.png
python3 scripts/keep_procedural.py
python3 ../claude_shared/gutter_fill.py texturing/demonhead_upload.glb textures/demonhead_basecolor_graded.png \
  textures/demonhead_region_mask.png textures/demonhead_normal_1k.png textures/demonhead_mr_1k.png \
  textures/demonhead_emission_mask.png --in-place
python3 scripts/tier_ramps.py
scripts/step.sh export_glb.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_demonhead_lod0.glb export/xeen_demonhead_runtime_lod0.glb
/snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_demonhead_runtime_lod0.glb" \
  "$here/export/xeen_demonhead_lods.glb" --mesh-node Head 2>&1 | grep "LOD triangles"
python3 scripts/shrink_shadow_lods.py export/xeen_demonhead_lods.glb export/xeen_demonhead_lods_shadowfix.glb
python3 ../claude_shared/region_variants.py export/xeen_demonhead_lods_shadowfix.glb export/xeen_demonhead_skin.glb \
  textures/demonhead_ramps.json --extra Demonhead pbr.metallicFactor=0 --extra Demonhead openyamm_specular=0
python3 ../claude_shared/emission.py export/xeen_demonhead_skin.glb export/xeen_demonhead_prelod.glb \
  --material Demonhead --mask textures/demonhead_emission_mask.png \
  --color xdh_demon=1.0,0.22,0.04 --color xdh_devil=1.0,0.78,0.18 --strength 0.9 --pulse 0.2,2.0
rm -f export/xeen_demonhead_lods.geometry.glb
LV=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python
LOD_REPAIR_RUN=far LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 $LV lodrepair/scripts/repair.py --world xeen \
  --source export/xeen_demonhead_prelod.glb xeen_demonhead | tail -2
step=$(python3 -c "import json;r=json.load(open('lodrepair/work/far/xeen_demonhead/result.json'));assert r['passed'], 'far LODs not passing';print(r['chosen'])")
echo "FAR LOD step $step" 
cp "lodrepair/work/far/xeen_demonhead/$step.glb" export/xeen_demonhead.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_demonhead.glb | tail -1
if [[ "${1:-}" == "--install" ]]; then
  python3 "$repo/tools/install_model.py" export/xeen_demonhead.glb --world xeen
fi
ls -la export/xeen_demonhead.glb
