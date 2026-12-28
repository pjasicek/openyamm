#!/bin/bash
# renders of the paint sets for the picture model: views.sh <set ...>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1
/snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python $P/scripts/paint/views.py -- "$@" 2>&1 | grep -E "^SET|Error|error"
