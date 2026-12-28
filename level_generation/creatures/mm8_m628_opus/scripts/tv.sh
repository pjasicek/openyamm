#!/usr/bin/env bash
# tv.sh <px> <glb> <out> <tiers> spec...: tview.py here
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; px=$1; shift
A=(--background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/tview.py -- "$@")
bash $W/wave_heavy.sh g 6 env PX=$px MAPS=${MAPS:-work/maps} NOSHADOW=${NOSHADOW:-} /snap/bin/blender --gpu-backend opengl "${A[@]}" 2>&1 | grep "VIEW\|Error\|line "
