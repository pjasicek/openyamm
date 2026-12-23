#!/usr/bin/env bash
# look2.sh <glb> <tag> [tier]: body from four sides and close-ups, two Blenders side by side -> review/<tag>_body.png, <tag>_close.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; cd $P; T=${3:-0}
v() { /snap/bin/blender --background --factory-startup --python scripts/view.py -- "$1" "$2" $T "${@:3}" 2>&1 | grep "VIEW\|Error"; }; export -f v; export T
( v "$1" $P/review/$2_body.png Standing:0:0:5:0,0,.92:1.95 Standing:0:45:5:0,0,.92:1.95 Standing:0:180:5:0,0,.92:1.95 Standing:0:-60:5:0,0,.92:1.95 & 
v "$1" $P/review/$2_close.png Standing:0:0:5:0,-.1,1.3:.62 Standing:0:0:5:0,-.1,.98:.5 Standing:0:150:5:0,.05,1.3:.62 Standing:0:0:5:0,0,.62:.6 Standing:0:-40:0:-.33,-.05,.98:.32 Standing:0:-110:0:-.33,-.05,.98:.32 Standing:0:40:5:.3,-.05,1.05:.5 Standing:0:20:15:0,-.05,.2:.55 & wait )
