#!/bin/bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; W=$P/scripts/claude
bash $W/bl.sh 6 flesh.py 2>&1 | grep -v -E "^$|INFO|DEBUG" | cut -c1-900 | tail -12
python3 $W/fleshview.py $P/work/tmp/f1.png
