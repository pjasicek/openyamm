#!/usr/bin/env bash
# Strips of every clip as Codex left them, for the review.
set -u
S=$(dirname "$0"); P=$(readlink -f "$S/../.."); G=$P/work/before_claude/mm7_m302.glb; O=$P/work/film/claude; export OPENBLAS_NUM_THREADS=2
python3 -B "$S/film.py" "$G" Attack "$O/old_attack.jpg" k=6:30:2 v=eye,right,left hit=20 per=6 H=2.2 y=.85 &
python3 -B "$S/film.py" "$G" Hit "$O/old_hit.jpg" k=0:19:2 v=front,right per=10 w=300 h=340 &
python3 -B "$S/film.py" "$G" Death "$O/old_death.jpg" k=0:37:4 v=front,right per=10 w=360 h=330 y=.55 z=-.3 &
python3 -B "$S/film.py" "$G" Walking "$O/old_walk.jpg" k=0:30:4 v=front,right per=8 w=300 h=340 H=1.6 y=.66 &
wait
python3 -B "$S/film.py" "$G" Jog "$O/old_jog.jpg" k=0:21:3 v=front,right per=8 w=300 h=340 H=1.6 y=.66 &
python3 -B "$S/film.py" "$G" Fidget "$O/old_fidget.jpg" k=0:75:8 v=front,right per=10 w=280 h=340 H=1.5 y=.66 &
python3 -B "$S/film.py" "$G" Standing "$O/old_stand.jpg" k=0,27 v=front,q1,right,q2,back per=2 w=400 h=440 H=1.45 y=.66 &
wait
