#!/usr/bin/env bash
[[ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/PAUSE && -z ${ONSERVER:-} ]] && { echo "paused: work/PAUSE exists"; exit 0; }
# tv.sh <px> <glb> <out> <tiers> spec...: tview.py here with OpenGL
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; px=$1; shift
A=(--background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- "$@")
PX=$px NOSHADOW=${NOSHADOW:-} bash $W/heavy3.sh 6 /snap/bin/blender --gpu-backend opengl "${A[@]}" 2>&1 | grep "VIEW\|Error\|line "
