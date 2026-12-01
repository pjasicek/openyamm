#!/usr/bin/env bash
# Beholder Bat runtime GLB: compose -> grade -> eyeball texels back (keep_procedural) -> gutter fill (last step on
# every map) -> ramps -> export -> prepare -> LODs -> skin xbb_a (region ramps; specular only on the wet eyes through
# openyamm_specular_mask = the MR map's red channel; metallic 0) -> far LODs (LOD_PLAYBOOK.md ladder, project copy of
# lod_repair_claude/scripts in lodrepair/) -> winding check.
# --install: tools/install_model.py --world xeen. Usage: TOK=<lease token> scripts/build_runtime.sh [--install]
# Run it under output/xeen_model_remake/heavyslot.sh 16 (Blender LOD builds). bake_ao.py and bake_normal.py first
# after a layout or height change.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
python3 scripts/compose.py
python3 ../claude_shared/grade_basecolor.py --ao textures/beholderbat_ao_2k.png --fine 1.0 --local 0.3 \
  --ao-strength 0.5 --contrast 1.06 --saturation 1.1 textures/beholderbat_basecolor.png
python3 scripts/keep_procedural.py
python3 ../claude_shared/gutter_fill.py work/gutter_uv.npz textures/beholderbat_basecolor_graded.png \
  textures/beholderbat_region_mask.png textures/beholderbat_normal_1k.png textures/beholderbat_mr_1k.png --in-place
python3 scripts/tier_ramps.py > /dev/null
scripts/step.sh export_glb.py
python3 "$repo/tools/prepare_actor_glb.py" export/xeen_beholderbat_lod0.glb export/xeen_beholderbat_runtime_lod0.glb
/snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$here/export/xeen_beholderbat_runtime_lod0.glb" \
  "$here/export/xeen_beholderbat_lods.glb" --mesh-node Bat 2>&1 | grep "LOD triangles"
python3 ../claude_shared/region_variants.py export/xeen_beholderbat_lods.glb export/xeen_beholderbat_prelod.glb \
  textures/beholderbat_ramps.json --extra Beholderbat pbr.metallicFactor=0 --extra Beholderbat openyamm_specular=0.6 \
  --extra Beholderbat openyamm_specular_mask=true
rm -f export/xeen_beholderbat_lods.geometry.glb
LV=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python
LOD_REPAIR_RUN=far LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 $LV lodrepair/scripts/repair.py --world xeen \
  --source export/xeen_beholderbat_prelod.glb xeen_beholderbat | tail -2
step=$(python3 -c "import json;r=json.load(open('lodrepair/work/far/xeen_beholderbat/result.json'));assert r['passed'], 'far LODs not passing';print(r['chosen'])")
echo "FAR LOD step $step"
cp "lodrepair/work/far/xeen_beholderbat/$step.glb" export/xeen_beholderbat.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/xeen_beholderbat.glb | tail -1
if [[ "${1:-}" == "--install" ]]; then
  python3 "$repo/tools/install_model.py" export/xeen_beholderbat.glb --world xeen
fi
ls -la export/xeen_beholderbat.glb
