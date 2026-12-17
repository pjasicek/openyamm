#!/bin/bash
# Lane L1, 2026-12-11 (item 22): render the Corrupted Elf tier A bare head with a three-quarter camera added, into
# rob_corrupted_elf_claude/references_hd/heads/masters/a/base/ (00-04 + cameras.json), then compare 01-04 with L7's
# base_views/a/head/ (they must match: same cut, centre and scale).
set -u
REPO=/home/pjasicek/github/OpenYAMM
C=$REPO/level_generation/creatures
P=$C/rob_corrupted_elf_claude
OUT=$P/references_hd/heads/masters/a/base
mkdir -p $OUT
$REPO/tools/heavy.sh 16 /snap/bin/blender -b --factory-startup -P $C/rise_of_baa/scripts/l1_elf_head_render_3q.py -- \
    $P/work/heads/render_src/rob_corrupted_elf_a_candidate.glb $OUT head 2>&1 \
    | grep -E "dropping|elf render done|Error|rror|Traceback" | cut -c1-200 | tail -8
ls $OUT
python3 $C/rise_of_baa/scripts/l1_compare_dirs.py $P/references_hd/heads/base_views/a/head $OUT 01_front.png \
    02_back.png 03_left.png 04_right.png
