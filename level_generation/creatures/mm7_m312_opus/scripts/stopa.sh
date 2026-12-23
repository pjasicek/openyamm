#!/bin/bash
# stopa.sh: every STOP A picture into review/stop_a
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
cd "$(dirname "$0")"; O=../review/stop_a
python3 stopa.py > /dev/null & python3 traj.py $O/attack_trajectory.png &
python3 strip.py Attack $O/attack_strip_front.png -30/8 8 1.95 .88 0 5 8 10 13 16 19 21 22 23 24 27 31 35 39 48 & python3 strip.py Attack $O/attack_strip_side.png -90/5 8 2.0 .88 0 5 8 10 13 16 19 21 22 23 24 27 31 35 39 48 &
wait; python3 handstrip.py $O/hands_attack.png 6 9 13 19 24 27 &
for c in Walking Running Hit Death; do python3 strip.py $c $O/clip_$c.png $([[ $c == Death || $c == Hit ]] && echo 90/8 || echo -40/8) 8 2.05 .85 & done; wait
for c in Standing Fidget Fidget2 Fidget3 Talk; do python3 strip.py $c $O/clip_$c.png -25/8 8 2.05 .85 & done; wait; ls $O
