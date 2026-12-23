#!/usr/bin/env bash
# hand_strips.sh <tag> "<clip> [frames first last]" ...: strips, five at a time
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; t=$1; shift; mkdir -p $P/review/hand
printf "%s\n" "$@" | xargs -P 5 -I{} sh -c 'set -- {}; /snap/bin/blender --background --factory-startup --threads 5 --python '$P'/scripts/hand_strip.py -- '$P'/export/mm8_m412.glb '$P'/review/hand/'$t'_$1.png 1 $* 2>&1 | grep "STRIP\|Error"'
