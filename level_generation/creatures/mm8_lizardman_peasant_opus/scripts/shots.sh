#!/usr/bin/env bash
# shots.sh: the standing previews of the painted game mesh
P=$(dirname "$(dirname "$(readlink -f "$0")")"); s() { bash $P/scripts/bl.sh 6 tshot.py "$@" | grep -iE "rror|SHOT"; }
s $P/review/p2_tiers.png 1.95 700 all 0,0:0,0,.93 45,0:0,0,.93 180,0:0,0,.93 & s $P/review/p2_front.png 1.15 1600 a 35,8:0,0,1.35 & s $P/review/p2_back.png 1.15 1600 a 145,10:0,0,1.35 & s $P/review/p2_arm.png .8 1600 a 80,5:.3,0,1.15 & wait
