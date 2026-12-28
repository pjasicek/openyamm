#!/usr/bin/env bash
# stop_a_films.sh: strips and films of STOP A into review/claude/stop_a3/ (attack from six sides, donors side by side, all other clips; films = twice normal speed, then one fifth)
set -u
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); G=$P/export/mm7_m302_c.glb; O=$P/review/claude/stop_a3; mkdir -p $O; export OPENBLAS_NUM_THREADS=1; F="python3 -B $S/film.py $G"; K=4,8,12,15,17,18,19,20,21,22,23,24,26,28,30,32,34,36,38,40; A="floor=1 hit=20 per=10 w=340 h=360"
run() { while [ "$(jobs -rp | wc -l)" -ge 6 ]; do wait -n; done; "$@" & }
run $F Attack $O/attack_eye.jpg k=$K v=eye $A H=1.75 y=.80 z=.2
run $F Attack $O/attack_front.jpg k=$K v=front,back $A H=1.95 y=.82
run $F Attack $O/attack_sides.jpg k=$K v=right,left $A H=1.95 y=.82 z=.2
run $F Attack $O/attack_quarters.jpg k=$K v=q1,q2 $A H=1.95 y=.82 z=.15
run $F Attack $O/attack_above.jpg k=$K v=top $A H=1.95 y=.75 z=.2
run $F Hit $O/hit.jpg k=0,1,2,3,4,5,6,7,8,9,10,11,12,13,15,17 floor=1 v=front,right per=8 w=340 h=360 H=1.75
run $F Death $O/death.jpg k=0,5,9,11,12,13,14,15,16,17,18,19,20,21,23,25,27,29,31,33,36 floor=1 v=front,right per=7 w=400 h=330 H=1.55 y=.60 z=-.3
run $F Dead $O/dead.jpg k=0 floor=1 v=front,right,q1,left,back,top per=1 w=760 h=440 H=1.1 y=.25 z=-.3
run $F Standing $O/standing.jpg k=0,14,27,40 v=front,right per=4 w=360 h=420 H=1.5 y=.68
run $F Fidget $O/fidget.jpg k=0,8,14,20,30,40,50,60 v=front,left,q2 per=8 w=320 h=380 H=1.5 y=.68
run $F Walking $O/walk.jpg k=0,4,8,12,16,20,24,28 v=front,right per=8 w=320 h=360 H=1.55 y=.66
run $F Jog $O/run.jpg k=0,3,6,8,11,14,17,20 v=front,right per=8 w=320 h=360 H=1.65 y=.68
run $F Attack $O/attack_eye_front.mp4 v=eye,front hit=20 w=480 h=480 H=1.95 y=.82 z=.15 mp4=1
run $F Attack $O/attack_right_left.mp4 v=right,left hit=20 w=480 h=480 H=1.95 y=.82 z=.15 mp4=1
run $F Attack $O/attack_quarters.mp4 v=q1,q2 hit=20 w=480 h=480 H=1.95 y=.82 z=.15 mp4=1
for c in Hit Death Fidget Walking Jog; do run $F $c $O/film_$c.mp4 v=front,right w=440 h=440 H=1.8 y=.68 z=$([ $c = Death ] && echo -.25 || echo .1) mp4=1; done
wait
