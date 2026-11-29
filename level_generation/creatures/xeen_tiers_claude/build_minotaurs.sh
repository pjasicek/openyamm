#!/bin/bash
# D-202: rebuild xeen_m484 (the Gorgon's bronze skin xmin_gorgon) from the installed MM8 source. Run from the repo root.
#   level_generation/creatures/xeen_tiers_claude/build_minotaurs.sh <work dir>
# then check_winding.py and tools/install_model.py export/xeen_m484.glb --world xeen.
set -euo pipefail
T=level_generation/creatures/xeen_tiers_claude; W=${1:?work dir}; mkdir -p "$W"
python3 $T/xeen_tiers.py assets_source/worlds/mm8/models/mm8_m484.glb "$W/s1.glb" $T/spec_minotaurs.json
python3 $T/add_region.py "$W/s1.glb" "$W/s2.glb" $T/body_minotaurs_eyes.json
python3 $T/add_region.py "$W/s2.glb" "$W/s3.glb" $T/body_minotaurs_horns.json
python3 $T/add_region.py "$W/s3.glb" "$W/s4.glb" $T/body_minotaurs_fur.json
python3 $T/metal_skin.py "$W/s4.glb" "$W/s5.glb" $T/metal_minotaurs.json
python3 - "$W" <<'PY'
import sys; sys.path.insert(0, 'level_generation/creatures/xeen_tiers_claude')
import xeen_tiers as xt
doc, b = xt.read(sys.argv[1] + '/s5.glb')
m = doc['materials'][0]
xt.texture_image(doc, b, m['extras']['openyamm_region_mask']['index']).convert('RGBA').split()[1].save(sys.argv[1] + '/eye_mask.png')
PY
# the eyes' dull green glow (descriptor cast glow 75/147/116 in linear), LOD0 material of the Gorgon only
python3 level_generation/creatures/claude_shared/emission.py "$W/s5.glb" $T/export/xeen_m484.glb \
  --material M484_B_xmin_gorgon --mask "$W/eye_mask.png" --color xmin_gorgon=0.070,0.292,0.175 --strength 1.2
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py $T/export/xeen_m484.glb
