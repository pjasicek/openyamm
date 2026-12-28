#!/bin/bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/wave_heavy.sh h 6 env BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions TMPDIR=$P/work/tmp /snap/bin/blender --background --factory-startup --python $P/scripts/dump_body.py > $P/work/logs/dump.log 2>&1
grep -E "BASE|factor|Error|no folder" $P/work/logs/dump.log
