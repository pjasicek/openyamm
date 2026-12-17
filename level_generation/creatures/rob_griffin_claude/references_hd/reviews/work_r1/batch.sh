#!/bin/bash
# usage: batch.sh <project dir> <base masters dir> <maestro A> [maestro C]
set -e
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_griffin_claude/references_hd/reviews/work_r1/prep.py
PROJ=$1
BASE=$2
NAT=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native
W=$PROJ/references_hd/reviews/work_r1
mkdir -p "$W"
python3 $P flat $NAT/$3/standing_views.png $W/maestro_A.png 2
python3 $P flat $NAT/$3/attack_front.png $W/maestro_A_attack.png 2
if [ -n "$4" ]; then
  python3 $P flat $NAT/$4/standing_views.png $W/maestro_C.png 2
  python3 $P flat $NAT/$4/attack_front.png $W/maestro_C_attack.png 2
fi
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
  python3 $P pair $BASE/$v.png $PROJ/references_hd/$v.png $W/pairA_$v.png 2400
  python3 $P alpha $PROJ/references_hd/$v.png
  python3 $P diff $BASE/$v.png $PROJ/references_hd/$v.png $W/diffA_$v.png
  if [ -d $PROJ/references_hd/tier_c ]; then
    python3 $P pair $BASE/$v.png $PROJ/references_hd/tier_c/$v.png $W/pairC_$v.png 2400
    python3 $P alpha $PROJ/references_hd/tier_c/$v.png
    python3 $P diff $BASE/$v.png $PROJ/references_hd/tier_c/$v.png $W/diffC_$v.png
  fi
done
