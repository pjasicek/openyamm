#!/usr/bin/env bash
# chest.sh <glb> <out.png> [tier]: the open shirt from the front, two sides and close
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; cd $P
../../../tools/heavy.sh 8 /snap/bin/blender --background --factory-startup --python scripts/view.py -- "$1" "$2" "${3:-0}" Standing:0:0:5:0,-.1,1.47:.42 Standing:0:-35:5:0,-.1,1.47:.42 Standing:0:35:5:0,-.1,1.47:.42 Standing:0:0:5:0,-.1,1.55:.62 2>&1 | grep "VIEW\|Error"
