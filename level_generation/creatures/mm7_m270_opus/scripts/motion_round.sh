#!/bin/bash
# clips -> weights of the mail -> clips -> lining, then the light measures. Log: work/logs/motion_round.txt; it ends with "MOTION fin".
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; export OMP_NUM_THREADS=4; A="Standing Attack Walking Jog Hit Fidget Death"
{ python3 -W ignore -B $P/scripts/clips.py $A
if [ "$1" != "noweights" ]; then python3 -W ignore -B $P/scripts/skirt_weights.py; python3 -W ignore -B $P/scripts/clips.py $A; fi
python3 -W ignore -B $P/scripts/lining_in.py
python3 -W ignore -B $P/scripts/stretch.py Standing Attack Walking Jog Hit Fidget Death Dead; python3 -W ignore -B $P/scripts/wingcut.py; python3 -W ignore -B $P/scripts/fall.py; echo "MOTION fin"; } > $P/work/logs/motion_round.txt 2>&1
