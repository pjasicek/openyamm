#!/bin/bash
# face.sh: skin, eyes and hair again, then the head against the master
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp OMP_NUM_THREADS=4
cd /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/scripts; python3 body.py > ../work/body.log 2>&1 || tail -3 ../work/body.log; python3 fit.py; [[ $1 == all ]] && python3 extras.py | tail -1 | cut -c1-80
python3 facelook.py ../review/inputs/fl.png hi big; python3 facelook.py ../review/inputs/fl2.png hi
