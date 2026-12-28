#!/bin/bash
# mesh and clips again, without gates and pictures
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; T=$P/work/tmp
for s in build attack others carry tall clear; do $PY $P/scripts/cr/$s.py > $T/$s.txt 2>&1 || { echo FAILED $s; tail -5 $T/$s.txt; exit 1; }; done; echo again ok; grep TRIANGLES $T/build.txt | cut -c1-60
