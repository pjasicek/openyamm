#!/bin/bash
# after foot.json: skin and everything after it
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts; export OPENBLAS_NUM_THREADS=6 OMP_NUM_THREADS=6
python3 $S/skin.py && python3 $S/sculpt.py && python3 $S/parts.py && python3 $S/low.py && python3 $S/pic.py low foot body && python3 $S/rig_mesh.py && python3 $S/clips2.py && python3 $S/closeups.py $S/../work/tmp/cu_foot.png foot && echo S5DONE
