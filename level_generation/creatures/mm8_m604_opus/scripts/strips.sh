#!/bin/bash
# (Attack, front: free cloth, because the hips turn away from the raised thigh.) Both strips of all clips: strip3.py (front: motion in the plane of the stride), strip2.py (contact in space; rear strip and Death as free cloth). strips.sh -> work/tmp/sim_<clip>_Loin?.npz
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; export T=1
one() { c=$1; case $c in Walk2|Jog|Sprint) OWN=0 W2=.04 WI=.7 WD=8 KB=.1 TAG=_g ./py strip3.py $c F;; Attack) KB=.12 DA=6 WD=3 ./py strip2.py $c F; return;; *) OWN=.35 W2=.055 KB=.1 TAG=_g ./py strip3.py $c F;; esac; GUIDE=_g SUB=6 KB=.12 ./py strip2.py $c F; }
for c in ${CLIPS:-Walk2 Jog Sprint Attack Hit Fidget}; do one $c > work/logs/strip_${c}F.txt 2>&1 & ./py strip2.py $c B > work/logs/strip_${c}B.txt 2>&1 & done
[ -z "$CLIPS" ] && for q in F B; do DA=7 WD=9 GR=2 F0=37 SG=1.1 ./py strip2.py Death $q > work/logs/strip_Death$q.txt 2>&1 & done; wait; tail -qn 1 work/logs/strip_*.txt | cut -c1-700
