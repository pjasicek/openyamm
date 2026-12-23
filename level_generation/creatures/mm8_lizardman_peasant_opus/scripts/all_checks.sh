#!/usr/bin/env bash
# all_checks.sh: final.sh, then on that export at the same time: game pictures, see-through on every LOD, gait gate, motion gate, film strips from the GLB itself
P=$(dirname "$(dirname "$(readlink -f "$0")")"); L=$P/work/logs; G=$P/export/mm8_lizardman_peasant.glb; R=$P/review; B=$P/scripts/bl.sh
bash $P/scripts/final.sh > $L/final_run3.txt 2>&1; grep "BUILT\|FAIL\|LOOK\|rror" $L/final_run3.txt | cut -c1-200; python3 $P/scripts/clay_glb.py > /dev/null 2>&1
(bash $P/scripts/games.sh > $L/games_run.txt 2>&1) & (bash $P/scripts/holes_all.sh > $L/holes_run.txt 2>&1; grep "SEE Liz" $L/holes_run.txt) & (bash $P/scripts/gait.sh $G > $L/gait_final_glb2.txt 2>&1; tail -1 $L/gait_final_glb2.txt) & (LIMIT=900 TAIL=70 bash $B 6 gate.py > $L/gate_all_final.txt 2>&1; cut -c1-200 $L/gate_all_final.txt) &
(bash $B 5 glbfilm.py $G $R/g_attack.png clip=Attack n=11 az=20:4,90:4 px=460 size=1.95; bash $B 5 glbfilm.py $G $R/g_blow.png clip=Attack:18-30 n=7 az=20:4,90:4,-50:10 px=560 size=1.8; bash $B 5 glbfilm.py $G $R/g_run.png clip=Run,Sprint,Walk n=9 az=35:4,90:4 px=420 size=1.95) > $L/film1.txt 2>&1 &
(bash $B 5 glbfilm.py $G $R/g_death.png clip=Death n=12 az=35:12,90:4 px=460 size=2.3 c=0,.35,.75; bash $B 5 glbfilm.py $G $R/g_dead.png clip=Dead:0-0 n=1 az=0:60,-60:20,50:25 px=900 size=1.6 c=0,.25,.25; for h in L R; do bash $B 5 glbfilm.py $G $R/g_hand_$h.png clip=Attack:4-32 n=10 az=0:4,90:4 px=420 size=.62 follow=B_${h}_Hand; done) > $L/film2.txt 2>&1 &
wait; cut -c1-60 $L/games_run.txt; echo ALL DONE
