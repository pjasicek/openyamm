#!/usr/bin/env bash
# Brood runtime chain after paint.py: material -> prepare_actor_glb -> skinned LOD0/1 + shadow LODs (Blender) ->
# region ramps (5 skins) -> ember/acid emission per skin -> work/body_detailed.glb. Far LODs: repair.py afterwards.
# Run inside a hive slot (it starts Blender). Usage: scripts/build_runtime.sh
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
R=/home/pjasicek/github/OpenYAMM
S=$R/level_generation/creatures/claude_shared
cd "$P"
python3 scripts/material.py "$P" body work/skeleton.glb work/body_textured.glb
python3 $R/tools/prepare_actor_glb.py work/body_textured.glb work/body_lod0.glb
/snap/bin/blender -b --factory-startup --python-exit-code 1 --python $R/tools/build_actor_lods.py -- work/body_lod0.glb work/body_standard_lods.glb --mesh-node BroodBody > work/lods.log 2>&1
grep -iE "lod|error" work/lods.log | tail -5
python3 $S/region_variants.py work/body_standard_lods.glb work/body_ramped.glb textures/body_ramps.json \
  --extra HesperBody openyamm_specular=0 --extra HesperBody pbr.metallicFactor=0
# H-61: C, D and the Mother glow a weak sickly yellow-green (hue about 74 degrees); D and the Mother then get the
# mask raised to the power 3 (only the deepest crack cores glow) at a lower factor, so flesh and chitin dominate.
python3 $S/emission.py work/body_ramped.glb work/body_emissive.glb --material HesperBody --mask textures/body_emission.png \
  --pulse .16,2.7 --color hh_brood_a=.95,.32,.04 --color hh_brood_b=.95,.62,.08 --color hh_brood_c=.34,.46,.08 \
  --color hh_brood_d=.24,.33,.06 --color hh_brood_mother=.26,.35,.065
python3 $S/emission.py work/body_emissive.glb work/body_detailed.glb --material HesperBody_D --mask textures/body_emission.png \
  --gamma 3 --pulse .16,2.7 --color .24,.33,.06
python3 $S/emission.py work/body_detailed.glb work/body_detailed.glb --material HesperBody_MOTHER \
  --mask textures/body_emission.png --gamma 3 --pulse .16,2.7 --color .26,.35,.065
echo RUNTIME_DONE
