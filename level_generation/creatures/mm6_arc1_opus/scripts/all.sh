#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus/work/tmp
# all.sh: model from the changed step on -> game mesh -> rig -> clips (after gear.py, garments.py, hair.py, skin.py changes)
D=$(dirname "$(realpath "$0")"); TAIL=60 bash "$D/bl.sh" "high.py" "low.py" "rig_mesh.py" "py:clips.py"
