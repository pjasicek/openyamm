#!/usr/bin/env bash
# C-02 Pruner: the runtime chain from work/<layout>/lod0.glb (export.py) to export/kr_pruner.glb, as run for the
# install of 2026-12-05 (values read back from that export). Blender (the LODs) runs in a Kore heavy slot via bl.sh.
#   level_generation/creatures/kr_pruner_claude/scripts/runtime.sh [layout_v1]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_pruner_claude
layout="${1:-layout_v1}"
work="$project/work/$layout"
cd "$repo"
python3 tools/prepare_actor_glb.py "$work/lod0.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_pruner_claude lods.py "$layout"
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" "$work/tiers.glb" \
    "$project/textures/variants.json" --extra Pruner_Body openyamm_specular=0
# The lens: signal cyan, self-lit, a slow 6 % pulse.
python3 level_generation/creatures/claude_shared/emission.py "$work/tiers.glb" "$project/export/kr_pruner.glb" \
    --material Pruner_Eye --color 0.11,0.75,0.79 --strength 1.5 --pulse 0.06,2.4
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/kr_pruner.glb"
