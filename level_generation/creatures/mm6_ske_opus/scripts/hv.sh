#!/usr/bin/env bash
# hv.sh <args of head_view.py>: in a heavy place
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; bash $P/../opus_wave/wave_heavy.sh g 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/head_view.py -- "$@" 2>&1 | grep "VIEW\|Error\|line "
