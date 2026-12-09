#!/usr/bin/env bash
# C-03 Hung Hive: the runtime chain from work/<layout>/lod0.glb (export.py) to export/kr_hung_hive_actor.glb, as run
# for the install of 2026-12-05 (values read back from that export). Blender (the LODs) runs in a Kore heavy slot.
#   level_generation/creatures/kr_hung_hive_actor_claude/scripts/runtime.sh [layout_v2]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=level_generation/creatures/kr_hung_hive_actor_claude
layout="${1:-layout_v2}"
work="$project/work/$layout"
cd "$repo"
python3 tools/prepare_actor_glb.py "$work/lod0.glb" "$work/prepared.glb"
level_generation/creatures/kr_shared/bl.sh kr_hung_hive_actor_claude lods.py "$layout"
python3 level_generation/creatures/claude_shared/region_variants.py "$work/initial_lods.glb" "$work/tiers.glb" \
    "$project/textures/variants.json" --extra Hive_Body openyamm_specular=0
# The comb's amber glow: its brighter cells (textures/emission.png), a slow 8 % pulse over 3 s.
python3 level_generation/creatures/claude_shared/emission.py "$work/tiers.glb" "$project/export/kr_hung_hive_actor.glb" \
    --material Hive_Body --mask "$project/textures/emission.png" --color 1.0,0.55,0.12 --strength 0.9 \
    --pulse 0.08,3.0
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$project/export/kr_hung_hive_actor.glb"
python3 "$project/scripts/static_copies.py"
