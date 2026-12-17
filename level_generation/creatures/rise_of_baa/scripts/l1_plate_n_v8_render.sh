#!/bin/bash
# Lane L1, 2026-12-11 (orchestrator item 2: plate woman N head masters v8 on the v7 model, 0 credits): freezes copies
# of L10's v7 LOD0 exports (A, B, C) into rise_of_baa/work_l1/plate_n_head/src/ and renders each tier's head in the
# four head cameras (l1_witch_head_render.py, front axis -y) into .../plate_n_head/render_<t>/.
#     l1_plate_n_v8_render.sh [probe]
set -eu
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_plate_woman_n_claude/export
W=$C/rise_of_baa/work_l1/plate_n_head
mkdir -p $W/src
for t in a b c; do
    f=rob_plate_woman_lod0.glb
    [ $t = a ] || f=rob_plate_woman_${t}_lod0.glb
    [ -f $W/src/$t.glb ] || cp $P/$f $W/src/$t.glb
done
sha256sum $W/src/*.glb
for t in a b c; do
    mkdir -p $W/render_$t
    $C/rise_of_baa/scripts/heavyslot.sh 8 $R/tools/run_creature_blender.sh \
        level_generation/creatures/rise_of_baa/scripts/l1_witch_head_render.py $W/src/$t.glb $W/render_$t -y ${1:-}
    ls $W/render_$t
done
