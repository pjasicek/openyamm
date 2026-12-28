#!/usr/bin/env bash
# views.sh <set ...>: repaint_views.py through the slots of lead H
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; cd $P; export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions TMPDIR=$P/work/tmp
LOCAL=1 ../opus_wave/wave_heavy.sh h 6 timeout 2400 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python scripts/repaint_views.py -- "$@" 2>&1 | grep "SET\|Error\|line"; echo VIEWSDONE
