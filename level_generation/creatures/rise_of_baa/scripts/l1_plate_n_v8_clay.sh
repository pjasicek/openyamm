#!/bin/bash
# Lane L1, 2026-12-11 (plate woman N head_v8): clay renders (workbench, geometry only) of the frozen v7 heads in the
# same head cameras, into rise_of_baa/work_l1/plate_n_head/clay_<t>/, for the face landmarks.
set -eu
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
W=$C/rise_of_baa/work_l1/plate_n_head
for t in ${@:-a b c}; do
    mkdir -p $W/clay_$t
    $C/rise_of_baa/scripts/heavyslot.sh 8 $R/tools/run_creature_blender.sh \
        level_generation/creatures/rise_of_baa/scripts/l1_head_render_clay.py $W/src/$t.glb $W/clay_$t -y
    cmp <(python3 -m json.tool $W/clay_$t/cameras.json | grep -v glb) \
        <(python3 -m json.tool $W/render_$t/cameras.json | grep -v glb) && echo "clay_$t cameras = render cameras"
done
