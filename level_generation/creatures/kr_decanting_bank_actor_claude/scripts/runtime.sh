#!/usr/bin/env bash
# C-20 Decanting Bank: the runtime chain from the composed textures to export/kr_decanting_bank_actor.glb
# (re-runnable). Blender (export, LODs) runs in a Kore heavy slot via bl.sh.
#   level_generation/creatures/kr_decanting_bank_actor_claude/scripts/runtime.sh [layout_v1]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_decanting_bank_actor_claude
layout="${1:-layout_v1}"
work="$project/work/$layout"
cd "$repo"
mkdir -p "$project/export"
level_generation/creatures/kr_shared/bl.sh kr_decanting_bank_actor_claude export.py "$layout"
python3 tools/prepare_actor_glb.py "$work/lod0.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_decanting_bank_actor_claude lods.py "$layout"
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" "$work/tiers.glb" \
    "$project/textures/variants.json" --extra Bank_Body openyamm_specular=0
# The eye and side lights: signal cyan, self-lit, a slow 6 % pulse. The windows: warm amber light from inside.
python3 level_generation/creatures/claude_shared/emission.py "$work/tiers.glb" "$work/eye.glb" \
    --material Bank_Eye --color 0.11,0.75,0.79 --strength 1.5 --pulse 0.06,2.4
python3 level_generation/creatures/claude_shared/emission.py "$work/eye.glb" "$project/export/kr_decanting_bank_actor.glb" \
    --material Bank_Body --mask "$project/textures/emission.png" --color 1.0,0.62,0.22 --strength 0.7 --pulse 0.05,4.0
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/kr_decanting_bank_actor.glb"
python3 $project/scripts/write_binding.py
