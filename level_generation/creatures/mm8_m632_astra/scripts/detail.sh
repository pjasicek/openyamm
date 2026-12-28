#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
python3 "$p/scripts/detail.py" > "$p/review/a/detail.log"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$p/scripts/detail_blend.py" >> "$p/review/a/detail.log"
rm /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/tmp/detail.npz
