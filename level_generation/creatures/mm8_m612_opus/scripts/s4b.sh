#!/bin/bash
# sculpt, parts, game mesh and their pictures
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts; export OPENBLAS_NUM_THREADS=6 OMP_NUM_THREADS=6
[ "$1" = parts ] || python3 $S/sculpt.py || exit 1
python3 $S/parts.py && python3 $S/low.py && (python3 $S/pic.py high body head face & python3 $S/pic.py low body head face back foot & wait) && echo S4DONE
