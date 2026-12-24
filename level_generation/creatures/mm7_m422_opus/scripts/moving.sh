#!/bin/bash
# moving.sh <name>: the candidate filmed in motion from the side and the back: a private mount whose standing role plays Walking or Attack, on immobile bodies
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m422_opus; M=worlds/mm7/models; export TMPDIR=$P/work/tmp
for c in Walking Attack; do
  D=$P/work/cand_$c; mkdir -p $D/$M/textures; cp --remove-destination $P/work/cand/cooked/$M/mm7_m422.glb $D/$M/; cp --remove-destination $P/work/cand/cooked/$M/textures/* $D/$M/textures/
  python3 $P/scripts/standing_as.py $P/work/cand/cooked/$M/actors.yml $D/$M/actors.yml $c
  for t in 70,100,180 180,250,290; do
    sed "s#work/cand/cooked#work/cand_$c#" $P/scripts/ingame.py > $P/work/tmp/ingame_$c.py; sed -i "s#parents\[4\]#parents[5]#" $P/work/tmp/ingame_$c.py
    python3 -B $P/work/tmp/ingame_$c.py $P $1_${c}_${t%%,*} --world mm7 --cand --ids 415,416,417 --turn $t --faces 190 --pitch -.25 2>&1 | tail -1 &
  done; sleep 1
done; wait
