#!/bin/bash
# shots.sh "<name> <clips> <strip options>" ...: several film strips side by side -> work/tmp/<name>.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus
for j in "$@"; do set -- $j; n=$1; c=$2; shift 2; $P/py strip.py clips work/tmp/$n.png $c "$@" & done; wait
