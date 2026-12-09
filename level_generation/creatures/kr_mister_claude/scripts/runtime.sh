#!/usr/bin/env bash
# C-17 Mister: from the composed textures to export/kr_mister.glb (re-runnable; the LODs run in a Kore heavy slot
# through bl.sh). Needs work/layout_v1 (layout, paid paint kr_mister_retex_v1) and textures/.
#   level_generation/creatures/kr_mister_claude/scripts/runtime.sh
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_mister_claude
work="$project/work/final"
cd "$repo"
mkdir -p "$work" "$project/export"
python3 $project/scripts/rig.py $project/meshy/kr_mister_smart_topology_v1/model_urls_glb.glb "$work/rig.glb" \
    --layout $project/work/layout_v1/layout.npz --textures $project/textures
python3 tools/prepare_actor_glb.py "$work/rig.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_mister_claude lods.py
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" "$work/tiers.glb" \
    "$project/textures/variants.json" --extra Mister_Body openyamm_specular=0
# The lens: signal cyan, self-lit, a slow 6 % pulse.
python3 level_generation/creatures/claude_shared/emission.py "$work/tiers.glb" "$work/emitted.glb" \
    --material Mister_Eye --color 0.11,0.75,0.79 --strength 1.5 --pulse 0.06,2.4
# The flier rule (claude_shared/floor/README.md): the lowest point over the living clips meets the floor (it hovered
# 6 units over it); Death and Dead ease the lift out so the corpse rests on the floor.
python3 level_generation/creatures/claude_shared/floor/floor_fix.py "$work/emitted.glb" "$project/export/kr_mister.glb" \
    --hover -0.029547 Death Dead
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/kr_mister.glb"
python3 $project/scripts/write_binding.py
