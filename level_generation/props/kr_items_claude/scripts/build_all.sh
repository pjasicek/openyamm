#!/usr/bin/env bash
# One Blender heavy slot for all of route I's geometry: procedural items, arms, reliefs, then clay/texture review
# renders of the results. Run through lane P's gate:
#   level_generation/props/kr_structures_claude/tools/p_heavy.sh 16 scripts/build_all.sh
set -uo pipefail
cd "$(dirname "$0")/.."
B="/snap/bin/blender --background --factory-startup"
$B --python scripts/build_kr_items.py 2>&1 | grep -E "^BUILT|Error|Traceback" 
$B --python scripts/build_kr_arms.py 2>&1 | grep -E "^BUILT|Error|Traceback|line [0-9]+"
$B --python scripts/relief_kr.py 2>&1 | grep -E "^RELIEF|WINDING|Error|Traceback|line [0-9]+"
$B --python scripts/batch_render.py -- plain review/plain work/procedural/*.glb > /dev/null 2>&1
$B --python scripts/batch_render.py -- textured review/relief work/relief/*_export.glb > /dev/null 2>&1
echo BUILD_ALL_DONE
