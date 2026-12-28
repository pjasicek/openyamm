#!/bin/bash
# fit_all.sh <clips>: fit2.py for each clip side by side (settings of the mantle after panel 1), then into work/clips.npz
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; export SW=${SW:-.6} NP=4 ITS=${ITS:-30} WC=100 WT=${WT:-3} LIMDEG=${LIMDEG:-14} LM=${LM:-2} WV=${WV:-11} WA=6 WE=${WE:-1} WF=${WF:-.4} N0=2 N1=8 T=1
for c in "$@"; do ./py fit2.py $c > work/logs/fit2_$c.txt 2>&1 & done; wait
for c in "$@"; do tail -n 4 work/logs/fit2_$c.txt; done
./py fit_in.py "$@"
