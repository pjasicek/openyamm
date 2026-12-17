#!/bin/bash
# Lane L1, 2026-12-11 (coordinator item 21): render the Succubus's base head views with the witch's cameras, horns and
# staff removed, into rob_succubus_claude/references_hd/head/base_views/.
set -eu
REPO=/home/pjasicek/github/OpenYAMM
C=$REPO/level_generation/creatures
OUT=$C/rob_succubus_claude/references_hd/head/base_views
mkdir -p $OUT
$REPO/tools/heavy.sh 16 /snap/bin/blender -b --factory-startup -P $C/rise_of_baa/scripts/l1_succubus_head_render.py -- \
    $C/rob_succubus_claude/export/rob_succubus_lod0.glb $OUT $C/rob_witch_claude/references_hd/head/base_views/cameras.json \
    SuccubusHorn_A SuccubusStaff_A 2>&1 | grep -E "dropping|faces of|render done|Error|error" | head -20
ls $OUT
