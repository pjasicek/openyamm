#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# Rebuilds the detailed model from the body on: chain.sh [body] ; pictures into review/.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}
if [ "$1" = body ]; then $S/bl.sh body.py || exit 1; fi
( $S/bl.sh sleeve.py && $S/bl.sh dress.py ) > $P/work/logs/c1 2>&1 & a=$!
$S/bl.sh hair.py > $P/work/logs/c2 2>&1 & b=$!
wait $a; wait $b; tail -3 $P/work/logs/c1 $P/work/logs/c2 | cut -c1-300
$S/bl.sh high.py && $S/bl.sh shot.py $P/work/high.blend $P/review/torso.png views=front,tqr,left,back zoom=torso res=900 at=0,0,1.27 size=.95
