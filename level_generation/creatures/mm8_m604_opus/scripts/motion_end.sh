#!/bin/bash
# After mantle.sh and strips.sh: strip motion in, hair normals, freeze. motion_end.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; ./py strip_in.py; ./py floor.py; ./py sword_free.py; ./py hair_normals.py | tail -1; ./py freeze.py clips
