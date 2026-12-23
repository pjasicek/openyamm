#!/usr/bin/env bash
# cuff_look.sh <glb> <tag>: into both cuffs, standing and running -> review/<tag>_cuffs.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/view.py -- "$1" "$P/review/$2_cuffs.png" 1 "${@:3}" 2>&1 | grep "VIEW\|Error"
