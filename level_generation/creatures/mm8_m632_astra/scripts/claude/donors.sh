#!/bin/bash
# the three bare donor shots on this body, one strip each
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
for c in M R L; do SHOT=$c python3 $P/scripts/claude/look.py $P/work/tmp/d$c.png Attack .16,.3,.45,.6,.9,1.05,1.12,1.2,1.32,1.45,1.6,1.75 0,-90 0 1700 0,60,700 300 & done; wait
