#!/bin/bash
# Reviewer 3 checks for one V/N project: r3_check on every tier view (vs base if given) and the alpha histogram.
# usage: run.sh <project dir name> <base references_hd dir or ->
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
T=$C/rob_blooddrinker_claude/references_hd/reviews/work_r3
P=$C/$1/references_hd
B=$2
W=$P/reviews/work_r3
mkdir -p $W
for d in $P $P/tier_b $P/tier_c $P/prop_wings; do
  [ -d $d ] || continue
  for f in $d/0[0-4]_*.png; do
    [ -f $f ] || continue
    v=$(basename $f)
    if [ "$B" != "-" ] && [ -f $B/$v ] && [ $d != $P/prop_wings ]; then
      python3 $T/r3_check.py $W $f $B/$v
    else
      python3 $T/r3_check.py $W $f
    fi
  done
  python3 $T/alpha_hist.py $d/0[0-4]_*.png
done
