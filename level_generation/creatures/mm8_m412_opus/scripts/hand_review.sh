#!/usr/bin/env bash
# hand_review.sh <tag>: film strips of the sword hand for every clip (review/hand/<tag>_<clip>.png) and the hand gate (review/hand/<tag>_gate.txt), four jobs at a time
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; mkdir -p $P/review/hand; B="/snap/bin/blender --background --factory-startup --threads 6"
$B --python $P/scripts/hand_gate.py 2>&1 -- | grep -v "^Blender\|^$\|quit" > $P/review/hand/$1_gate.txt &
printf "%s\n" Standing Walking Running Sprint Attack Hit Fidget Look Death | xargs -P 4 -I{} sh -c "$B --python $P/scripts/hand_strip.py -- $P/export/mm8_m412.glb $P/review/hand/$1_{}.png 1 {} 9 2>&1 | grep 'STRIP\|Error'"; wait; cat $P/review/hand/$1_gate.txt | cut -c1-260
