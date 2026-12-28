#!/usr/bin/env bash
# every clip as strips for STOP A -> review/stopA/clip_<name>.png (cells 340 px high, 8 per row, one row or more per view)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; O=$P/review/stopB; s() { n=$1; shift; "$P/scripts/run.sh" strip.py "$O/clip_$n.png" "$n" h=340 "$@"; }
s Standing views=side,front f=0,14,28,42,56,70,84,96 & s Walk2 views=side,front every=4 & s Running views=side,front every=3 & s Sprint views=side,front f=0,3,5,8,10,13,16,19 & wait
s Attack views=side,front,q every=2 & s Hit views=side,front every=3 & s Fidget views=front,q f=0,8,14,20,26,34,42,48,54,60,66,72,76,78,80,81 & wait
F=f=0,4,8,12,16,20,24,28,31,34,37,40,44,48,52,57; "$P/scripts/run.sh" strip.py "$O/clip_Death_side.png" Death h=340 views=side room $F box=-2.35,0.95,-0.05,2.15 & "$P/scripts/run.sh" strip.py "$O/clip_Death_quarter.png" Death h=340 views=q,front room $F box=-1.05,2.15,-0.05,2.15 & wait
