#!/bin/bash
# The mantle after panel 1, everything: shape at rest, body motion, cloth, joints and weights, contact. mantle.sh [seat] [cloth] [ssdr] [fit] (default all). Reads work/panel1_state and work/shape_body.npz only; ends in work/rig.npz, work/clips.npz
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; [ $# = 0 ] && set -- seat cloth ssdr fit; M="Walk2 Jog Sprint Attack Hit Fidget Death"
for s in "$@"; do case $s in
seat) mv -f work/ssdr.npz work/tmp/ssdr_old.npz 2>/dev/null; LX=.96 LB=.95 N=400 GAP=5 FA=0 SQ=1 KU=.98 KF=.87 KS=1.12 FL=70 KB=3 KB_=.7 KUB=.55 BB=.05 SB=.1 CX=.9 T=4 ./py seat.py > work/logs/seat.txt; grep "width/200" work/logs/seat.txt; cp work/tmp/seat.npz work/seat.npz; ./py seat_in.py > work/logs/seat_in.txt; ./py bodyfix.py > work/logs/bodyfix.txt;;
cloth) for c in Standing $M; do IT=14 HL=.07 SG=1.3 T=1 AL=$([ $c = Attack ] && echo .35 || echo .55) ./py cloth2.py $c > work/logs/cloth2_$c.txt 2>&1 & done; wait; tail -qn 1 work/logs/cloth2_*.txt | cut -c1-140;;
ssdr) T=8 ./py ssdr.py > work/logs/ssdr.txt 2>&1; tail -n 10 work/logs/ssdr.txt | cut -c1-200;;
fit) ./py seat_in.py >> work/logs/seat_in.txt; ./py bodyfix.py > work/logs/bodyfix.txt; ./py cloth_in.py; bash scripts/fit_all.sh $M 2>&1 | grep -v "round [0-9 ]*:.*0.0 mm" ;;
esac; done
