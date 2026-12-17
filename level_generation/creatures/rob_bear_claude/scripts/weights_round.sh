#!/bin/bash
# Custom weights round: dump the rig, compute weights, apply, render the dominant-bone views.
#     weights_round.sh <rig in.blend> <tag>
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude
V=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
IN=$1
TAG=$2
bash $P/scripts/B.sh dump_rig.py "$IN" $P/work/rig_dump.npz
$V $P/scripts/weights_bear.py $P/work/rig_dump.npz $P/work/weights_$TAG.npz
bash $P/scripts/B.sh apply_weights.py "$IN" $P/work/weights_$TAG.npz $P/work/rig_$TAG.blend
bash $P/scripts/B.sh weight_view.py $P/work/rig_$TAG.blend $P/work/inspect/w_$TAG
python3 $P/scripts/hstack.py $P/work/inspect/w_${TAG}_sheet.png $P/work/inspect/w_${TAG}_right.png \
    $P/work/inspect/w_${TAG}_left.png $P/work/inspect/w_${TAG}_top.png $P/work/inspect/w_${TAG}_front.png \
    $P/work/inspect/w_${TAG}_under.png --height 330
