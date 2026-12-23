#!/bin/bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp
# cloth and fitting, then two pictures
S=$(dirname "$0"); python3 $S/fit.py && python3 $S/parts.py | cut -c1-200 && python3 $S/extras.py && python3 $S/look.py $S/../review/inputs/cloth_hi.png 0,-35 ${1:-1.45 .95} 1000 hi_cloth hi_extra skin2 && python3 $S/look.py $S/../review/inputs/cloth_b.png 90,180 ${1:-1.45 .95} 1000 hi_cloth hi_extra skin2
