#!/usr/bin/env bash
# C-07 Arborist: from the composed textures to export/kr_arborist.glb and export/kr_arborist_saw.glb (re-runnable;
# the LODs run in a Kore heavy slot through bl.sh). Needs work/layout_v3 (layout, paid paint; v1 and v2 failed the gate) and textures/.
#   level_generation/creatures/kr_arborist_claude/scripts/runtime.sh
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_arborist_claude
work="$project/work/final"
cd "$repo"
mkdir -p "$work" "$project/export"
python3 $project/scripts/rig.py $project/work/reduce/st_8k.glb "$work/rig.glb" \
    $project/meshy/kr_arborist_smart_topology_v1/model_urls_glb.glb \
    --layout $project/work/layout_v3/layout.npz --textures $project/textures
python3 $project/scripts/floor_pass.py "$work/rig.glb"
python3 $project/scripts/saw_pass.py "$work/rig.glb" $project/work/saw/kr_arborist_saw.glb
python3 tools/prepare_actor_glb.py "$work/rig.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_arborist_claude lods.py
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" "$work/tiers.glb" \
    "$project/textures/variants.json" --extra Arborist openyamm_specular=0
# The lens: signal cyan, self-lit, a slow 6 % pulse.
python3 level_generation/creatures/claude_shared/emission.py "$work/tiers.glb" "$project/export/kr_arborist.glb" \
    --material Arborist_Eye --color 0.11,0.75,0.79 --strength 1.5 --pulse 0.06,2.4
cp $project/work/saw/kr_arborist_saw.glb "$project/export/kr_arborist_saw.glb"
for glb in kr_arborist kr_arborist_saw; do
    python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/$glb.glb"
done
python3 $project/scripts/write_binding.py
