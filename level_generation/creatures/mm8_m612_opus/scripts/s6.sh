#!/bin/bash
# from the horns and claws on (the skin stays): parts, game mesh, rig, clips, clay GLB
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus/scripts; export OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
python3 $S/parts.py && python3 $S/low.py && python3 $S/rig_mesh.py && python3 $S/pic.py high head hand foot && python3 $S/pic.py low body head hand foot && python3 $S/clips2.py && python3 $S/folds.py fix && python3 $S/export_clay.py && python3 $S/motion.py > $S/../work/logs/gates/motion.txt && python3 $S/look_turn.py > $S/../work/logs/gates/look.txt && bash $S/gates.sh && echo ALLDONE
