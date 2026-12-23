#!/usr/bin/env bash
# nh.sh <out.png> [headclay args]: new_head.py, then the clay picture of its result
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python -B $P/scripts/new_head.py || exit 1
bash $P/scripts/bl.sh "headclay.py $*" | grep -- "->\|rror"
