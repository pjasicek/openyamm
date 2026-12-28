#!/bin/bash
# painted close-ups: close.sh <jobs.json>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; export TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1
/snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python $P/scripts/paint/close.py -- "$1" 2>&1 | grep -E "^CLOSE|Error|error|line "
