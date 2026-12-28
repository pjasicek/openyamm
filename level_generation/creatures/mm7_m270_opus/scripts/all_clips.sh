#!/bin/bash
# Clips, both GLBs: all_clips.sh [clip ...]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; export OMP_NUM_THREADS=4
python3 $P/scripts/clips.py "$@" || exit 1
/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python $P/scripts/export.py
