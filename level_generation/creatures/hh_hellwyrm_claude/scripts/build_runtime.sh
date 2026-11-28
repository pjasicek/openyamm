#!/usr/bin/env bash
# Hellwyrm runtime chain after the paints: compose -> LOD0 (new UVs, maps, clips, Socket_Crown) -> prepare -> skinned
# LOD1 + shadow LODs (Blender) -> region ramps (4 skins) -> lava-crack emission per skin -> work/body_detailed.glb.
# Far LODs: repair.py afterwards (finish.sh). Run inside a hive slot (it starts Blender). Usage: scripts/build_runtime.sh
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude
R=/home/pjasicek/github/OpenYAMM
S=$R/level_generation/creatures/claude_shared
cd "$P"
python3 scripts/compose.py body_paint_v1 head_paint_v1
python3 scripts/build_lod0.py work/lod0_textured.glb
python3 $R/tools/prepare_actor_glb.py work/lod0_textured.glb work/lod0_prepared.glb
/snap/bin/blender -b --factory-startup --python-exit-code 1 --python $R/tools/build_actor_lods.py -- work/lod0_prepared.glb \
  work/standard_lods.glb --mesh-node Hellwyrm > work/lods.log 2>&1
grep -iE "lod triangles|error" work/lods.log | tail -5
python3 $S/region_variants.py work/standard_lods.glb work/ramped.glb textures/ramps.json \
  --extra HwBody openyamm_specular=0 --extra HwBody pbr.metallicFactor=0 \
  --extra HwHead openyamm_specular=0 --extra HwHead pbr.metallicFactor=0
COLORS="--color hw_a=.95,.32,.04 --color hw_b=.95,.62,.08 --color hw_c=.91,.83,.54 --color hw_matriarch=.98,.55,.10"
python3 $S/emission.py work/ramped.glb work/emissive.glb --material HwBody --mask textures/body_emission.png \
  --pulse .18,3.1 $COLORS
python3 $S/emission.py work/emissive.glb work/body_detailed.glb --material HwHead --mask textures/head_emission.png \
  --pulse .18,3.1 $COLORS
echo RUNTIME_DONE
