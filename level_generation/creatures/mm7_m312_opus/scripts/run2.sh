#!/bin/bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp
S=$(dirname "$0"); python3 $S/fit.py; python3 $S/parts.py | tail -1 | cut -c 1-50 ;python3 $S/extras.py | tail -1 | cut -c 1-50 ; python3 $S/low.py | tail -1; python3 $S/see.py | head -1 | cut -c1-300
