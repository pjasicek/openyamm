#!/usr/bin/env bash
# C-13 Bloomstag: from the Blender rig GLB, the frozen layout and the composed textures to export/kr_bloomstag.glb
# (re-runnable; the LODs run in a Kore heavy slot through bl.sh).
#   level_generation/creatures/kr_bloomstag_claude/scripts/runtime.sh [rig version] [layout]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_bloomstag_claude
version="${1:-rig_v1}"
layout="${2:-layout_v1}"
work="$project/work/final"
cd "$repo"
mkdir -p "$work" "$project/export"
python3 level_generation/creatures/kr_shared/apply_layout.py "$project/work/$version/kr_bloomstag_rig.glb" \
    "$project/work/$layout/layout.npz" "$project/textures" "$work/textured.glb"
python3 tools/prepare_actor_glb.py "$work/textured.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_bloomstag_claude lods.py
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" \
    "$project/export/kr_bloomstag.glb" "$project/textures/variants.json" --extra Bloomstag_Body openyamm_specular=0
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/kr_bloomstag.glb"
python3 $project/scripts/write_binding.py
