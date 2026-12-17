#!/usr/bin/env bash
# rob_titan_sword: the installed MM7 titan sword (mm7_m414_sword) with an emissive pale blue-white blade
# (ORCHESTRATOR §5: the titans' lightning sword). Geometry, UVs and base colour unchanged; one grey blade mask as the
# emissive texture, the colour in the factor (CLAUDE_CREATURE_TEXTURES.md, "Emission"), a gentle pulse.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_titan_claude
base=$repo/assets_source/worlds/mm7/models/mm7_m414_sword.glb
mkdir -p "$p/work/sword" "$p/export"
python3 "$p/scripts/sword_blade_mask.py" "$base" "$p/work/sword/rob_titan_sword_blade.png" \
  --preview "$p/work/sword/blade_mask_preview.png"
python3 "$repo/level_generation/creatures/claude_shared/emission.py" "$base" "$p/export/rob_titan_sword.glb" \
  --material Sword_A --mask "$p/work/sword/rob_titan_sword_blade.png" --color 0.4,0.62,1.0 --strength 1.0 --pulse 0.2,0.8
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/rob_titan_sword.glb"
python3 "$p/scripts/geometry_unchanged.py" "$base" "$p/export/rob_titan_sword.glb"
python3 "$p/scripts/sword_preview.py" "$base" "$p/export/rob_titan_sword.glb" "$p/review/sword_emission.png"
