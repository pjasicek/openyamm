#!/usr/bin/env bash
# C-08 Hatch Warden: from the composed textures to export/kr_rail_turret.glb (re-runnable; the LODs run in a Kore heavy
# slot through bl.sh). Needs work/layout_v1 (layout, paid paint) and textures/.
#   level_generation/creatures/kr_rail_turret_claude/scripts/runtime.sh
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_rail_turret_claude
work="$project/work/final"
cd "$repo"
mkdir -p "$work" "$project/export"
python3 $project/scripts/rig.py $project/meshy/kr_rail_turret_smart_topology_v1/model_urls_glb.glb "$work/rig.glb" \
    --layout $project/work/layout_v1/layout.npz --textures $project/textures
python3 $project/scripts/death.py "$work/rig.glb"
python3 tools/prepare_actor_glb.py "$work/rig.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_rail_turret_claude lods.py
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" "$work/tiers.glb" \
    "$project/textures/variants.json" --extra Turret_Pod openyamm_specular=0
# The eye: signal cyan, self-lit, a 10 % pulse (a boss's eye watches).
python3 level_generation/creatures/claude_shared/emission.py "$work/tiers.glb" "$project/export/kr_rail_turret.glb" \
    --material Turret_Eye --color 0.11,0.75,0.79 --strength 2.0 --pulse 0.1,1.6
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/kr_rail_turret.glb"
python3 $project/scripts/write_binding.py
