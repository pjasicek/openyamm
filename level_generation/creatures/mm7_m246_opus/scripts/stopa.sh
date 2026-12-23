#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# lining on the final clips, hole numbers, film strips and the STOP A sheets; output in work/logs/stopa.txt
D=$(dirname "$(realpath "$0")"); PY=$D/../../claude_shared/gltf_venv/bin/python; L=$D/../work/logs
$PY $D/see.py line=70 | grep LINING; $PY $D/see.py > $L/see.txt &
$PY $D/film.py stopA_attack Attack n=12 rows=front,right,tq,rf,rr,lf S=220 & $PY $D/film.py stopA_blow Attack at=.87,.9,.93,.97,1.0,1.03,1.07,1.1,1.14,1.2 rows=front,right,rf,rr,lf S=240 & $PY $D/trace.py Attack 1.0 > $L/trace.txt &
$PY $D/film.py jog Jog n=10 rows=front,right,tq S=240 & $PY $D/film.py sprint Sprint n=10 rows=front,right,tq S=240 & $PY $D/film.py dead Death at=.4,.7,.9,1.0,1.1,1.2,1.4 rows=left,top,btq S=300 size=2.8 &
wait
for c in Hit Hit2 Look Fidget Aware Standing; do $PY $D/film.py c_$c $c n=8 rows=front,right,rf,lf S=220 & done; wait; $PY $D/sheets.py; echo finished
